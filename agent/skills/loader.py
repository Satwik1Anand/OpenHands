"""
AgentSkills-standard skill loader for the autonomous dev agent.

Implements load_skills_from_dir() following the OpenHands AgentSkills specification.
Each skill lives in its own directory under .agents/skills/ with a SKILL.md file.

SKILL.md frontmatter (YAML between --- delimiters):
    name:        str   required
    description: str   required
    triggers:    list  optional - keywords that auto-activate this skill
    license:     str   optional
    compatibility: str optional
    metadata:    dict  optional
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class SkillResources:
    skill_root: Path
    scripts: list = field(default_factory=list)
    references: list = field(default_factory=list)
    assets: list = field(default_factory=list)


@dataclass
class AgentSkill:
    name: str
    description: str
    content: str
    triggers: list = field(default_factory=list)
    source: Optional[Path] = None
    license: Optional[str] = None
    compatibility: Optional[str] = None
    metadata: dict = field(default_factory=dict)
    resources: Optional[SkillResources] = None
    is_agentskills_format: bool = True

    def matches_trigger(self, text: str) -> bool:
        low = text.lower()
        return any(kw.lower() in low for kw in self.triggers)

    @property
    def location(self) -> str:
        return str(self.source.parent) if self.source else self.name


_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def _parse_frontmatter(text: str):
    m = _FRONTMATTER_RE.match(text)
    if not m:
        return {}, text
    raw_yaml = m.group(1)
    body = text[m.end():]
    meta = _parse_simple_yaml(raw_yaml)
    return meta, body


def _get_indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def _parse_simple_yaml(yaml_text: str) -> dict:
    result: dict = {}
    lines = yaml_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        m = re.match(r"^(\w[\w\-]*):\s*(.*)", line)
        if not m:
            i += 1
            continue
        key = m.group(1).lower()
        raw_val = m.group(2).strip()
        if raw_val == ">":
            i += 1
            block_lines = []
            base_indent = _get_indent(line)
            while i < len(lines):
                nxt = lines[i]
                if nxt.strip() == "":
                    break
                if _get_indent(nxt) <= base_indent and nxt.strip():
                    break
                block_lines.append(nxt.strip())
                i += 1
            result[key] = " ".join(block_lines)
            continue
        if raw_val == "":
            i += 1
            sub_items = []
            sub_dict = {}
            base_indent = _get_indent(line)
            while i < len(lines):
                nxt = lines[i]
                if not nxt.strip():
                    break
                nxt_indent = _get_indent(nxt)
                if nxt_indent <= base_indent:
                    break
                nxt_stripped = nxt.strip()
                if nxt_stripped.startswith("- "):
                    sub_items.append(nxt_stripped[2:].strip())
                elif re.match(r"^\w[\w\-]*:", nxt_stripped):
                    sub_m = re.match(r"^(\w[\w\-]*):\s*(.*)", nxt_stripped)
                    if sub_m:
                        sub_dict[sub_m.group(1).lower()] = sub_m.group(2).strip()
                i += 1
            if sub_items:
                result[key] = sub_items
            elif sub_dict:
                result[key] = sub_dict
            continue
        if raw_val.startswith("[") and raw_val.endswith("]"):
            inner = raw_val[1:-1]
            result[key] = [v.strip().strip('"\'') for v in inner.split(",") if v.strip()]
            i += 1
            continue
        result[key] = raw_val.strip('"\'')
        i += 1
    return result


def discover_skill_resources(skill_dir: Path) -> SkillResources:
    resources = SkillResources(skill_root=skill_dir)
    scripts_dir = skill_dir / "scripts"
    if scripts_dir.is_dir():
        resources.scripts = sorted(scripts_dir.iterdir())
    refs_dir = skill_dir / "references"
    if refs_dir.is_dir():
        resources.references = sorted(refs_dir.iterdir())
    assets_dir = skill_dir / "assets"
    if assets_dir.is_dir():
        resources.assets = sorted(assets_dir.iterdir())
    return resources


def _load_skill_from_dir(skill_dir: Path) -> Optional[AgentSkill]:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return None
    try:
        text = skill_md.read_text(encoding="utf-8")
    except OSError as exc:
        logger.warning("Could not read %s: %s", skill_md, exc)
        return None
    meta, body = _parse_frontmatter(text)
    name = meta.get("name") or skill_dir.name
    description = meta.get("description") or body.split("\n")[0].lstrip("#").strip()
    triggers_raw = meta.get("triggers", [])
    if isinstance(triggers_raw, str):
        triggers = [t.strip() for t in triggers_raw.split(",") if t.strip()]
    elif isinstance(triggers_raw, list):
        triggers = [str(t).strip() for t in triggers_raw if t]
    else:
        triggers = []
    resources = discover_skill_resources(skill_dir)
    return AgentSkill(
        name=name.lower(),
        description=description,
        content=body.strip(),
        triggers=triggers,
        source=skill_md,
        license=meta.get("license"),
        compatibility=meta.get("compatibility"),
        metadata=meta.get("metadata") if isinstance(meta.get("metadata"), dict) else {},
        resources=resources,
    )


def load_skills_from_dir(skills_dir):
    """
    Load all AgentSkills (SKILL.md) from a directory.

    Returns (repo_skills, knowledge_skills, agent_skills) matching
    the OpenHands SDK load_skills_from_dir() interface.
    All loaded skills are returned in agent_skills dict.
    """
    from pathlib import Path as _Path
    skills_dir = _Path(skills_dir)
    if not skills_dir.is_dir():
        logger.warning("Skills directory not found: %s", skills_dir)
        return {}, {}, {}
    agent_skills = {}
    for entry in sorted(skills_dir.iterdir()):
        if not entry.is_dir():
            continue
        skill = _load_skill_from_dir(entry)
        if skill is None:
            continue
        if skill.name in agent_skills:
            logger.warning("Duplicate skill name '%s' - keeping first", skill.name)
            continue
        agent_skills[skill.name] = skill
        logger.debug("Loaded skill '%s' triggers=%s", skill.name, skill.triggers)
    logger.info("load_skills_from_dir: %d skills from %s", len(agent_skills), skills_dir)
    return {}, {}, agent_skills

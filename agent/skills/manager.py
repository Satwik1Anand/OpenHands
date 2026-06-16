"""
SkillsManager — progressive-disclosure skill injection for the autonomous dev agent.

Uses the AgentSkills standard (SKILL.md per directory) loaded via load_skills_from_dir().

Progressive disclosure model:
  1. <available_skills> block — ALL skills listed with name + description only
  2. <EXTRA_INFO> block      — FULL content injected ONLY for trigger-matched skills
  3. Agent can call invoke_skill(name) to explicitly load any skill

Skills are loaded from:
    {repo_root}/.agents/skills/          (primary — AgentSkills directories)
    {repo_root}/agent/skills/skills.md   (legacy fallback — monolithic markdown)

Usage:
    from agent.skills.manager import get_skills_manager

    mgr = get_skills_manager()
    injected = mgr.inject(context="add flask auth with login page")
    # Returns XML block with available_skills listing + EXTRA_INFO for matched skills
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Internal: legacy markdown skill (backward-compatible with skills.md)
# ---------------------------------------------------------------------------


@dataclass
class _LegacySkill:
    """A skill loaded from the monolithic skills.md file (legacy format)."""

    name: str
    keywords: list[str]
    content: str

    def matches(self, text: str) -> bool:
        low = text.lower()
        return any(k in low for k in self.keywords)


def _load_legacy_skills(markdown_path: Path) -> list[_LegacySkill]:
    """Parse the legacy skills.md file into _LegacySkill objects."""
    if not markdown_path.exists():
        return []

    text = markdown_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    skills: list[_LegacySkill] = []
    current_name: Optional[str] = None
    current_keywords: list[str] = []
    current_content: list[str] = []

    def flush():
        nonlocal current_name, current_keywords, current_content
        if current_name:
            skills.append(
                _LegacySkill(
                    name=current_name.strip().lower(),
                    keywords=[k.strip().lower() for k in current_keywords if k.strip()],
                    content="\n".join(current_content).strip(),
                )
            )
        current_name = None
        current_keywords = []
        current_content = []

    for line in lines:
        if line.startswith("## Skill:"):
            flush()
            current_name = line.split(":", 1)[1].strip()
            continue
        if current_name and line.lower().startswith("keywords:"):
            current_keywords = [p.strip() for p in line.split(":", 1)[1].split(",")]
            continue
        if current_name is not None:
            current_content.append(line)

    flush()
    return skills


# ---------------------------------------------------------------------------
# SkillsManager
# ---------------------------------------------------------------------------


class SkillsManager:
    """
    Loads AgentSkills from .agents/skills/ and provides progressive-disclosure
    injection into LLM prompts.

    Injection model:
      - ``inject(context)`` returns a block that:
          1. Lists ALL skills in an <available_skills> XML section (name + description only)
          2. Injects FULL content for trigger-matched skills in <EXTRA_INFO> sections
      - Legacy skills.md is used as a fallback when an agent-skills directory lacks coverage.
    """

    def __init__(
        self,
        skills_dir: Optional[Path] = None,
        legacy_md_path: Optional[Path] = None,
    ):
        # Resolve .agents/skills/ relative to repo root
        if skills_dir is None:
            _here = Path(__file__).parent          # agent/skills/
            _repo_root = _here.parent.parent       # repo root
            skills_dir = _repo_root / ".agents" / "skills"

        self._skills_dir = skills_dir

        # Resolve legacy skills.md
        if legacy_md_path is None:
            legacy_md_path = Path(__file__).with_name("skills.md")
        self._legacy_md_path = legacy_md_path

        # Load AgentSkills (primary)
        self._agent_skills = self._load_agent_skills()

        # Load legacy skills (fallback)
        self._legacy_skills = _load_legacy_skills(self._legacy_md_path)

        logger.info(
            "SkillsManager ready: %d AgentSkills + %d legacy skills",
            len(self._agent_skills),
            len(self._legacy_skills),
        )

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    def _load_agent_skills(self) -> dict:
        """Load SKILL.md files from .agents/skills/ using load_skills_from_dir."""
        try:
            from agent.skills.loader import load_skills_from_dir
        except ImportError:
            logger.warning("loader.py not found — AgentSkills unavailable")
            return {}

        _repo, _know, agent_skills = load_skills_from_dir(self._skills_dir)
        return agent_skills

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def skill_names(self) -> list[str]:
        """Return names of all loaded AgentSkills."""
        return list(self._agent_skills.keys())

    def skill_count(self) -> int:
        return len(self._agent_skills)

    def get_skill(self, name: str):
        """Return an AgentSkill by exact name, or None."""
        return self._agent_skills.get(name.lower())

    def invoke_skill(self, name: str) -> str:
        """
        Return full EXTRA_INFO injection for a single named skill.
        Mirrors the OpenHands SDK invoke_skill() behaviour.
        """
        skill = self._agent_skills.get(name.lower())
        if skill is None:
            return f"<!-- skill '{name}' not found -->"
        return _format_extra_info(skill)

    def available_skills_xml(self) -> str:
        """
        Return <available_skills> XML block listing all skills with descriptions.
        This is what goes into the system prompt (progressive disclosure part 1).
        """
        if not self._agent_skills:
            return ""
        lines = ["<available_skills>"]
        for skill in self._agent_skills.values():
            lines.append("  <skill>")
            lines.append(f"    <name>{skill.name}</name>")
            desc = (skill.description or "").replace("\n", " ").strip()
            lines.append(f"    <description>{desc}</description>")
            if skill.source:
                lines.append(f"    <location>{skill.source}</location>")
            lines.append("  </skill>")
        lines.append("</available_skills>")
        return "\n".join(lines)

    def inject(self, context: str) -> str:
        """
        Progressive-disclosure injection for a given context string.

        Returns a combined string containing:
          1. <available_skills> — all skills listed (name + description only)
          2. <EXTRA_INFO> blocks — full content for each trigger-matched skill

        Falls back to legacy keyword injection when no AgentSkills match.
        """
        if not context:
            return ""

        # Part 1: available skills listing (always included if any skills exist)
        available_xml = self.available_skills_xml()

        # Part 2: trigger-matched full content
        extra_info_blocks: list[str] = []

        if self._agent_skills:
            for skill in self._agent_skills.values():
                if skill.triggers and skill.matches_trigger(context):
                    extra_info_blocks.append(_format_extra_info(skill))
        
        # Fallback to legacy skills.md when no AgentSkills triggers fired
        if not extra_info_blocks and self._legacy_skills:
            matched_legacy = [s for s in self._legacy_skills if s.matches(context)]
            if matched_legacy:
                blocks = "\n\n".join(
                    f"### Skill: {s.name}\n{s.content}" for s in matched_legacy
                )
                fallback_block = (
                    "\n\n---\n## SKILLS (legacy fallback)\n\n"
                    + blocks
                    + "\n---\n"
                )
                if available_xml:
                    return f"\n\n{available_xml}\n{fallback_block}"
                return fallback_block

        if not available_xml and not extra_info_blocks:
            return ""

        parts = []
        if available_xml:
            parts.append(available_xml)
        parts.extend(extra_info_blocks)
        return "\n\n" + "\n\n".join(parts) + "\n"


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------


def _format_extra_info(skill) -> str:
    """Format a single AgentSkill as an <EXTRA_INFO> injection block."""
    triggered_by = skill.triggers[0] if skill.triggers else skill.name
    lines = [
        "<EXTRA_INFO>",
        f'The following information has been included based on a keyword match for "{triggered_by}".',
        f"Skill location: {skill.location}",
        "(Use this path to resolve relative file references in the skill content below)",
        "",
        skill.content,
        "</EXTRA_INFO>",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Singleton accessor
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def get_skills_manager() -> SkillsManager:
    """Return the singleton SkillsManager instance."""
    return SkillsManager()

"""agent.skills — AgentSkills loader and injection manager."""

from agent.skills.loader import (
    AgentSkill,
    SkillResources,
    discover_skill_resources,
    load_skills_from_dir,
)
from agent.skills.manager import SkillsManager, get_skills_manager

__all__ = [
    "AgentSkill",
    "SkillResources",
    "SkillsManager",
    "discover_skill_resources",
    "get_skills_manager",
    "load_skills_from_dir",
]

"""Shared helpers: paths, frontmatter parsing, skill enumeration."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCES = REPO_ROOT / "sources"
SKILLS_DIR = SOURCES / "skills"
BUNDLE = SOURCES / "bundle.md"
IGNORE = SOURCES / "ignore.txt"
DIST = REPO_ROOT / "dist"
SCHEMA = REPO_ROOT / "schemas" / "skill.schema.json"
BUDGETS = REPO_ROOT / "budgets.yaml"

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)


@dataclass
class Skill:
    path: Path                  # sources/skills/<name>/SKILL.md
    frontmatter: dict[str, Any]
    body: str                   # markdown after the frontmatter

    @property
    def name(self) -> str:
        return self.frontmatter["name"]

    @property
    def dir(self) -> Path:
        return self.path.parent

    @property
    def platforms(self) -> list[str]:
        return self.frontmatter.get("platforms", ["claude", "copilot", "codex"])


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    m = FRONTMATTER_RE.match(text)
    if not m:
        raise ValueError("missing YAML frontmatter (no leading --- block)")
    fm = yaml.safe_load(m.group(1)) or {}
    if not isinstance(fm, dict):
        raise ValueError("frontmatter must be a YAML mapping")
    return fm, m.group(2)


def load_skill(skill_md: Path) -> Skill:
    text = skill_md.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)
    return Skill(path=skill_md, frontmatter=fm, body=body)


def iter_skills() -> list[Skill]:
    if not SKILLS_DIR.exists():
        return []
    skills: list[Skill] = []
    for skill_md in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        skills.append(load_skill(skill_md))
    return skills


def load_budgets() -> dict[str, Any]:
    return yaml.safe_load(BUDGETS.read_text(encoding="utf-8"))


def skill_budget(skill: Skill, budgets: dict[str, Any]) -> dict[str, int]:
    fm_override = skill.frontmatter.get("token_budget")
    if fm_override:
        return fm_override
    overrides = budgets.get("skill_overrides") or {}
    if skill.name in overrides:
        return overrides[skill.name]
    return budgets["skill_body_default"]

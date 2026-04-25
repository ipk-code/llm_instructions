"""Render sources/ -> dist/codex/.

Layout:
  dist/codex/
    AGENTS.md
    .codex/skills/<name>/SKILL.md  (+ references/, assets/)
"""
from __future__ import annotations

import shutil
from pathlib import Path

import yaml

from .. import common

PLATFORM = "codex"
OWNED_PATHS = ("AGENTS.md", ".codex/skills")

_STRIP = {"applies_to", "platforms", "token_budget"}


def _emit_skill(skill: common.Skill, out_root: Path) -> None:
    fm = {k: v for k, v in skill.frontmatter.items() if k not in _STRIP}
    out_dir = out_root / ".codex" / "skills" / skill.name
    out_dir.mkdir(parents=True, exist_ok=True)
    body = f"---\n{yaml.safe_dump(fm, sort_keys=False).strip()}\n---\n\n# {skill.name}\n\n{skill.body.lstrip()}"
    (out_dir / "SKILL.md").write_text(body, encoding="utf-8")
    for sub in ("references", "assets", "scripts"):
        src = skill.dir / sub
        if src.is_dir():
            shutil.copytree(src, out_dir / sub, dirs_exist_ok=True)


def render(out_root: Path) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "AGENTS.md").write_text(common.BUNDLE.read_text(encoding="utf-8"), encoding="utf-8")
    for skill in common.iter_skills():
        if PLATFORM in skill.platforms:
            _emit_skill(skill, out_root)

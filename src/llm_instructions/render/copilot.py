"""Render sources/ -> dist/copilot/.

Layout:
  dist/copilot/.github/
    copilot-instructions.md                 # bundle.md verbatim
    instructions/<name>.instructions.md     # frontmatter rewritten

Frontmatter rewrite:
  - keep `description`
  - `applies_to` -> `applyTo` (joined with ',' if multiple — Copilot expects a single glob string)
  - drop everything else (name, allowed-tools, platforms, token_budget)
"""
from __future__ import annotations

from pathlib import Path

import yaml

from .. import common

PLATFORM = "copilot"
OWNED_PATHS = (".github/copilot-instructions.md", ".github/instructions")


def _copilot_frontmatter(skill: common.Skill) -> dict:
    fm: dict = {"description": skill.frontmatter["description"]}
    globs = skill.frontmatter.get("applies_to") or ["**"]
    fm["applyTo"] = ",".join(globs) if len(globs) > 1 else globs[0]
    return fm


def _emit_skill(skill: common.Skill, out_root: Path) -> None:
    fm = _copilot_frontmatter(skill)
    out_dir = out_root / ".github" / "instructions"
    out_dir.mkdir(parents=True, exist_ok=True)
    body = f"---\n{yaml.safe_dump(fm, sort_keys=False).strip()}\n---\n\n{skill.body.lstrip()}"
    (out_dir / f"{skill.name}.instructions.md").write_text(body, encoding="utf-8")


def render(out_root: Path) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    gh = out_root / ".github"
    gh.mkdir(parents=True, exist_ok=True)
    (gh / "copilot-instructions.md").write_text(
        common.BUNDLE.read_text(encoding="utf-8"), encoding="utf-8"
    )
    for skill in common.iter_skills():
        if PLATFORM in skill.platforms:
            _emit_skill(skill, out_root)

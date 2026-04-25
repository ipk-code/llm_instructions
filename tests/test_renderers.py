"""Unit tests for the per-platform renderers (Copilot frontmatter rewrite)."""
from __future__ import annotations

from pathlib import Path

from llm_instructions.common import Skill
from llm_instructions.render.copilot import _copilot_frontmatter


def _skill(**fm_extra) -> Skill:
    fm = {"name": "x", "description": "Use when test."}
    fm.update(fm_extra)
    return Skill(path=Path("/tmp/x/SKILL.md"), frontmatter=fm, body="body")


def test_copilot_frontmatter_drops_claude_fields():
    skill = _skill(**{"allowed-tools": ["Bash"]})
    out = _copilot_frontmatter(skill)
    assert "name" not in out
    assert "allowed-tools" not in out
    assert "platforms" not in out
    assert out["description"] == "Use when test."


def test_copilot_frontmatter_single_glob_unchanged():
    out = _copilot_frontmatter(_skill(applies_to=["**/*.py"]))
    assert out["applyTo"] == "**/*.py"


def test_copilot_frontmatter_multiple_globs_joined():
    out = _copilot_frontmatter(_skill(applies_to=["**/*.py", "**/*.ts"]))
    assert out["applyTo"] == "**/*.py,**/*.ts"


def test_copilot_frontmatter_defaults_to_universal_glob():
    out = _copilot_frontmatter(_skill())
    assert out["applyTo"] == "**"

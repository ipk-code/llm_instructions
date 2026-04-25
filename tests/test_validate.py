"""Unit tests for the lint functions in llm_instructions.validate."""
from __future__ import annotations

from llm_instructions.validate import _lint_bundle, _lint_description, _lint_skill_body


def test_broad_scan_phrase_caught():
    errors: list[str] = []
    _lint_skill_body("x", "Read all files in the repo.", errors)
    assert any("broad-scan phrase" in e for e in errors)


def test_negative_rule_without_rationale_caught():
    errors: list[str] = []
    _lint_skill_body("x", "Don't ship broken code.", errors)
    assert any("negative rule without rationale" in e for e in errors)


def test_negative_rule_with_rationale_passes():
    errors: list[str] = []
    _lint_skill_body("x", "Don't ship broken code, because users notice.", errors)
    assert errors == []


def test_h1_in_body_caught():
    errors: list[str] = []
    _lint_skill_body("x", "# Title\nbody text.", errors)
    assert any("H1" in e for e in errors)


def test_oversized_example_block_caught():
    errors: list[str] = []
    block = "\n".join(f"line{i}" for i in range(15))
    _lint_skill_body("x", f"text\n\n```python\n{block}\n```\n", errors)
    assert any(">10" in e for e in errors)


def test_description_missing_trigger_caught():
    errors: list[str] = []
    _lint_description("x", "A skill that does things.", errors)
    assert any("trigger phrase" in e for e in errors)


def test_description_with_trigger_passes():
    errors: list[str] = []
    _lint_description("x", "Use when the user asks.", errors)
    assert errors == []


def test_bundle_overflow_caught():
    errors: list[str] = []
    body = "\n".join(f"- bullet {i}" for i in range(10))
    _lint_bundle(body, errors)
    assert any("max 8" in e for e in errors)


def test_bundle_within_limit_passes():
    errors: list[str] = []
    body = "\n".join(f"- bullet {i}" for i in range(5))
    _lint_bundle(body, errors)
    assert errors == []


def test_bundle_empty_caught():
    errors: list[str] = []
    _lint_bundle("", errors)
    assert any("empty" in e for e in errors)

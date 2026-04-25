"""Schema + minimalism lints. `python -m llm_instructions.validate`."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

from . import common

TRIGGER_RE = re.compile(r"\b(use when|when the user|when called|when a)\b", re.IGNORECASE)
H1_RE = re.compile(r"^# [^\n]+$", re.MULTILINE)
NEGATIVE_RULE_RE = re.compile(r"\b(do not|don't|never)\b[^.]*\.", re.IGNORECASE)
RATIONALE_RE = re.compile(r"\b(because|why:|reason:)\b", re.IGNORECASE)
EXAMPLE_BLOCK_RE = re.compile(r"```[a-zA-Z]*\n(.*?)```", re.DOTALL)
BROAD_SCAN_PHRASES = (
    "all files",
    "every file",
    "entire repo",
    "entire codebase",
    "scan the codebase",
    "scan the repo",
    "list every",
    "read everything",
    "the whole project",
)


def _load_schema() -> Draft202012Validator:
    return Draft202012Validator(json.loads(common.SCHEMA.read_text(encoding="utf-8")))


def _lint_skill_body(name: str, body: str, errors: list[str]) -> None:
    if H1_RE.search(body):
        errors.append(f"{name}: SKILL body must not contain an H1 (the renderer adds the title).")

    lower = body.lower()
    for phrase in BROAD_SCAN_PHRASES:
        if phrase in lower:
            errors.append(
                f"{name}: body contains broad-scan phrase '{phrase}' — use targeted paths instead."
            )

    for m in NEGATIVE_RULE_RE.finditer(body):
        sentence = m.group(0)
        # rationale must appear within the same sentence or immediately after
        if not RATIONALE_RE.search(sentence):
            errors.append(
                f"{name}: negative rule without rationale — '{sentence.strip()}' "
                "(add a 'because' / 'why:' clause)."
            )

    for m in EXAMPLE_BLOCK_RE.finditer(body):
        block = m.group(1)
        lines = block.count("\n")
        if lines > 10:
            errors.append(
                f"{name}: example block has {lines} lines (>10). Compress or split."
            )


def _lint_description(name: str, description: str, errors: list[str]) -> None:
    if not TRIGGER_RE.search(description):
        errors.append(
            f"{name}: description missing a trigger phrase "
            "(start with 'Use when…' or 'When the user…')."
        )


def _lint_bundle(text: str, errors: list[str]) -> None:
    if not text.strip():
        errors.append("bundle: sources/bundle.md is empty.")
        return
    bullets = [ln for ln in text.splitlines() if ln.lstrip().startswith(("- ", "* "))]
    if len(bullets) > 8:
        errors.append(
            f"bundle: {len(bullets)} bullets total (max 8 = 5 rules + 3 pointers). "
            "Move overflow into a skill."
        )


def run() -> int:
    errors: list[str] = []

    if not common.BUNDLE.exists():
        errors.append("missing sources/bundle.md")
    else:
        _lint_bundle(common.BUNDLE.read_text(encoding="utf-8"), errors)

    if not common.IGNORE.exists():
        errors.append("missing sources/ignore.txt")

    schema = _load_schema()
    skills = common.iter_skills()
    if not skills:
        errors.append("no skills found in sources/skills/")
    seen_names: set[str] = set()
    for skill in skills:
        rel = skill.path.relative_to(common.REPO_ROOT)
        for err in schema.iter_errors(skill.frontmatter):
            errors.append(f"{rel}: schema: {err.message}")
        if "name" in skill.frontmatter:
            n = skill.frontmatter["name"]
            if n in seen_names:
                errors.append(f"{rel}: duplicate skill name '{n}'.")
            seen_names.add(n)
            if n != skill.path.parent.name:
                errors.append(
                    f"{rel}: name '{n}' does not match folder '{skill.path.parent.name}'."
                )
            _lint_description(n, skill.frontmatter.get("description", ""), errors)
            _lint_skill_body(n, skill.body, errors)

    if errors:
        for e in errors:
            print(f"  ✗ {e}", file=sys.stderr)
        print(f"\n{len(errors)} validation error(s).", file=sys.stderr)
        return 1
    print(f"validate: OK ({len(skills)} skill(s), bundle, ignore)")
    return 0


if __name__ == "__main__":
    sys.exit(run())

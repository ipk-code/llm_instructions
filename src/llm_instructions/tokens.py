"""Token counter + budget table. Run as `python -m llm_instructions.tokens`."""
from __future__ import annotations

import sys

import tiktoken

from . import common

_ENC = None


def encoder() -> "tiktoken.Encoding":
    global _ENC
    if _ENC is None:
        _ENC = tiktoken.get_encoding("cl100k_base")
    return _ENC


def count(text: str) -> int:
    return len(encoder().encode(text))


def report() -> int:
    """Print the budget table; return non-zero if any hard_max is exceeded."""
    budgets = common.load_budgets()
    rc = 0
    rows: list[tuple[str, int, int, int, str]] = []

    bundle_text = common.BUNDLE.read_text(encoding="utf-8") if common.BUNDLE.exists() else ""
    n = count(bundle_text)
    b = budgets["bundle"]
    status = _status(n, b["target"], b["hard_max"])
    if n > b["hard_max"]:
        rc = 1
    rows.append(("bundle", n, b["target"], b["hard_max"], status))

    for skill in common.iter_skills():
        n = count(skill.body)
        b = common.skill_budget(skill, budgets)
        status = _status(n, b["target"], b["hard_max"])
        if n > b["hard_max"]:
            rc = 1
        rows.append((f"skill/{skill.name}", n, b["target"], b["hard_max"], status))

    name_w = max(len(r[0]) for r in rows)
    print(f"{'artifact':<{name_w}}  {'tokens':>7}  {'target':>7}  {'hard':>5}  status")
    print("-" * (name_w + 35))
    for name, n, t, h, s in rows:
        print(f"{name:<{name_w}}  {n:>7}  {t:>7}  {h:>5}  {s}")
    return rc


def _status(n: int, target: int, hard: int) -> str:
    if n > hard:
        return "FAIL"
    if n > target:
        return "warn"
    return "ok"


if __name__ == "__main__":
    sys.exit(report())

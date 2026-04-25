"""Render sources/ -> dist/<platform>/ for all three platforms."""
from __future__ import annotations

import shutil
import sys

from . import common
from .render import claude, codex, copilot

RENDERERS = {
    "claude": claude.render,
    "codex": codex.render,
    "copilot": copilot.render,
}


def main() -> int:
    if common.DIST.exists():
        shutil.rmtree(common.DIST)
    common.DIST.mkdir(parents=True)
    for name, render in RENDERERS.items():
        out = common.DIST / name
        render(out)
        print(f"build: {name} -> {out.relative_to(common.REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

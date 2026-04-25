"""`llm-instructions sync --target <path> --platform claude|copilot|codex|all`."""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from . import common
from .render import claude as claude_r
from .render import codex as codex_r
from .render import copilot as copilot_r

OWNED = {
    "claude": claude_r.OWNED_PATHS,
    "codex": codex_r.OWNED_PATHS,
    "copilot": copilot_r.OWNED_PATHS,
}


def _sync_one(platform: str, target: Path, dry_run: bool) -> None:
    src_root = common.DIST / platform
    if not src_root.exists():
        raise SystemExit(f"sync: {src_root} does not exist — run `make build` first.")

    for rel in OWNED[platform]:
        src = src_root / rel
        dst = target / rel
        if src.is_file():
            print(f"  [{platform}] file {dst}")
            if not dry_run:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
        elif src.is_dir():
            print(f"  [{platform}] dir  {dst}/")
            if not dry_run:
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src, dst)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="llm-instructions")
    sub = p.add_subparsers(dest="cmd", required=True)

    sync = sub.add_parser("sync", help="copy dist/<platform>/* into a target repo")
    sync.add_argument("--target", required=True, type=Path)
    sync.add_argument(
        "--platform",
        required=True,
        choices=["claude", "copilot", "codex", "all"],
    )
    sync.add_argument("--dry-run", action="store_true")

    args = p.parse_args(argv)

    if args.cmd == "sync":
        target = args.target.expanduser().resolve()
        if not target.is_dir():
            raise SystemExit(f"sync: target {target} is not a directory.")
        platforms = ["claude", "copilot", "codex"] if args.platform == "all" else [args.platform]
        for plat in platforms:
            _sync_one(plat, target, args.dry_run)
        if args.dry_run:
            print("(dry run — no files written)")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())

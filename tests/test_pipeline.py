"""Integration tests: run validate / build / sync end-to-end against the real sources."""
from __future__ import annotations

import subprocess
import sys

from llm_instructions import build, common
from llm_instructions.cli import _sync_one


def test_validator_passes_on_clean_sources():
    result = subprocess.run(
        [sys.executable, "-m", "llm_instructions.validate"],
        cwd=common.REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_full_build_produces_all_three_platforms():
    assert build.main() == 0
    for plat in ("claude", "codex", "copilot"):
        assert (common.DIST / plat).is_dir(), f"missing dist/{plat}/"


def test_claude_dist_has_expected_files():
    build.main()
    root = common.DIST / "claude"
    assert (root / "CLAUDE.md").is_file()
    assert (root / ".claudeignore").is_file()
    skills = list((root / ".claude" / "skills").iterdir())
    assert len(skills) >= 5  # 5 seed skills + commit-workflow


def test_copilot_instructions_files_have_apply_to(tmp_path):
    build.main()
    inst_dir = common.DIST / "copilot" / ".github" / "instructions"
    code_review = (inst_dir / "code-review.instructions.md").read_text(encoding="utf-8")
    assert "applyTo:" in code_review
    assert "name:" not in code_review.split("---", 2)[1]


def test_sync_writes_only_owned_paths(tmp_path):
    build.main()
    # pre-existing file outside owned paths must survive sync
    sentinel = tmp_path / "USER_FILE.md"
    sentinel.write_text("hand-written content", encoding="utf-8")
    _sync_one("claude", tmp_path, dry_run=False)
    assert sentinel.read_text(encoding="utf-8") == "hand-written content"
    assert (tmp_path / "CLAUDE.md").is_file()
    assert (tmp_path / ".claude" / "skills").is_dir()


def test_sync_dry_run_writes_nothing(tmp_path):
    build.main()
    _sync_one("codex", tmp_path, dry_run=True)
    assert not (tmp_path / "AGENTS.md").exists()
    assert not (tmp_path / ".codex").exists()

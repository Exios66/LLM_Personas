"""Tests for portal generate.py output path safety."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
GENERATE = REPO_ROOT / "courtroom" / "portal" / "generate.py"


def test_validate_output_path_refuses_transcript_directory(tmp_path: Path) -> None:
    transcripts = tmp_path / "transcripts"
    transcripts.mkdir()
    (transcripts / "2026-05-30-example.md").write_text("# test\n", encoding="utf-8")

    result = subprocess.run(
        [
            sys.executable,
            str(GENERATE),
            "--output",
            str(transcripts),
            "--force",
        ],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "Refusing to delete" in result.stderr


def test_validate_output_path_requires_force_for_non_default(tmp_path: Path) -> None:
    target = tmp_path / "somewhere"
    target.mkdir()
    (target / "keep.txt").write_text("precious", encoding="utf-8")

    result = subprocess.run(
        [sys.executable, str(GENERATE), "--output", str(target)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "--force" in result.stderr
    assert (target / "keep.txt").exists()


def test_validate_output_path_refuses_real_transcripts_dir() -> None:
    """Exercise the source-path guard on the actual courtroom/transcripts dir."""
    import importlib.util

    import pytest

    spec = importlib.util.spec_from_file_location("portal_generate", GENERATE)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    with pytest.raises(SystemExit):
        mod._validate_output_path(mod.BASE_DIR / "transcripts", force=True)
    assert any((mod.BASE_DIR / "transcripts").glob("*.md"))


def test_skip_gitmal_does_not_require_force(tmp_path: Path) -> None:
    out = tmp_path / "custom"
    out.mkdir()
    result = subprocess.run(
        [sys.executable, str(GENERATE), "--output", str(out), "--skip-gitmal"],
        cwd=str(REPO_ROOT), capture_output=True, text=True,
    )
    assert "Refusing to clean" not in result.stderr

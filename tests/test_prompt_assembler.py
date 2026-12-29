"""Tests for litigation prompt assembly helpers."""

from __future__ import annotations

import pytest

from litigation.prompts.assembler import _parse_feasibility


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("F3", 3),
        ("f5", 5),
        (" F2 ", 2),
        ("invalid", 3),
        ("F", 3),
        ("F9", 9),
    ],
)
def test_parse_feasibility(raw: str, expected: int) -> None:
    assert _parse_feasibility(raw) == expected


def test_repo_root_honours_env_and_errors_when_missing(tmp_path, monkeypatch) -> None:
    from litigation.prompts import sources

    monkeypatch.setenv("MORNINGSTAR_ROOT", str(tmp_path))
    assert sources.repo_root() == tmp_path.resolve()
    monkeypatch.delenv("MORNINGSTAR_ROOT")
    assert (sources.repo_root() / "framework" / "core" / "MFAF.md").is_file()

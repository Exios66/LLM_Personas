"""Link rewriting for the generated Posit site (scripts/build_posit_site_pages.py)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "build_posit_site_pages", ROOT / "scripts" / "build_posit_site_pages.py"
)
assert _spec and _spec.loader
bsp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bsp)

BLOB = "https://github.com/Exios66/LLM_Personas/blob/main/"
TREE = "https://github.com/Exios66/LLM_Personas/tree/main/"


def rewrite(text: str, src: str = "docs/onboarding.md", dest: str = "guide/quick-start.md") -> str:
    return bsp.rewrite_repo_links(text, src, dest)


def test_link_to_published_page_points_at_its_site_page() -> None:
    assert rewrite("[c](commands.md)") == "[c](command-reference.md)"
    assert rewrite("[m](../framework/core/MFAF.md)") == "[m](../core/mfaf.md)"


def test_anchor_survives_rewrite() -> None:
    assert rewrite("[s](commands.md#session)") == "[s](command-reference.md#session)"


def test_link_to_published_transcript_points_at_its_site_page() -> None:
    out = rewrite("[t](../courtroom/transcripts/2026-07-25-agentic-production-mutation-controls.md)")
    assert out == "[t](../courtroom/transcripts/2026-07-25-agentic-production-mutation-controls.md)"


def test_link_to_unpublished_file_points_at_github() -> None:
    assert rewrite("[w](../web/README.md)") == f"[w]({BLOB}web/README.md)"


def test_link_to_directory_points_at_github_tree() -> None:
    assert rewrite("[d](../courtroom/transcripts/)") == f"[d]({TREE}courtroom/transcripts/)"


def test_external_anchor_and_missing_links_are_unchanged() -> None:
    text = "[a](https://example.com) [b](#top) [c](does-not-exist.md) [e](mailto:x@example.com)"
    assert rewrite(text) == text

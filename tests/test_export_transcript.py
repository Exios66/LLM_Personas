"""Regression tests for courtroom portal transcript export paths and parsing."""

from __future__ import annotations

import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPORT_SCRIPT = REPO_ROOT / "courtroom" / "portal" / "export_transcript.py"


def _load_export_module():
    spec = importlib.util.spec_from_file_location("export_transcript", EXPORT_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_transcripts_dir_resolves_to_courtroom_transcripts():
    """Export script must read courtroom/transcripts, not courtroom/courtroom/transcripts."""
    mod = _load_export_module()
    expected = REPO_ROOT / "courtroom" / "transcripts"
    assert mod.TRANSCRIPTS_DIR == expected
    assert mod.TRANSCRIPTS_DIR.exists()


def test_extract_title_from_h1():
    mod = _load_export_module()
    path = Path("2026-02-15-framework-enhancement-analysis.md")
    content = "# Framework Enhancement Analysis\n\nBody."
    assert mod.extract_title(path, content) == "Framework Enhancement Analysis"


def test_extract_title_from_dated_filename():
    mod = _load_export_module()
    path = Path("2026-02-15-framework-enhancement-analysis.md")
    assert mod.extract_title(path, "") == "Framework Enhancement Analysis"


def test_resolve_transcript_path_accepts_repo_root_prefix():
    """README documents courtroom/transcripts/foo.md from repo root."""
    mod = _load_export_module()
    sample = "2026-02-15-framework-enhancement-analysis.md"
    resolved = mod.resolve_transcript_path(f"courtroom/transcripts/{sample}")
    expected = REPO_ROOT / "courtroom" / "transcripts" / sample
    assert resolved == expected
    assert resolved.exists()


def test_resolve_transcript_path_accepts_courtroom_relative_prefix():
    mod = _load_export_module()
    sample = "2026-02-15-framework-enhancement-analysis.md"
    resolved = mod.resolve_transcript_path(f"transcripts/{sample}")
    expected = REPO_ROOT / "courtroom" / "transcripts" / sample
    assert resolved == expected
    assert resolved.exists()


def test_md_to_html_leaves_code_blocks_intact():
    mod = _load_export_module()
    md = "Intro\n\n```python\ndef f(**kwargs):\n    my_var_name = 1\n- not a list\n```\n\nafter `snake_case_id` and _emph_\n"
    html = mod.md_to_html(md)
    assert '<pre><code class="language-python">def f(**kwargs):\n    my_var_name = 1\n- not a list</code></pre>' in html
    assert "<code>snake_case_id</code>" in html
    assert "<em>emph</em>" in html
    assert "<strong>" not in html and "<li>" not in html


def test_md_to_html_does_not_italicise_snake_case_prose():
    mod = _load_export_module()
    html = mod.md_to_html("see state_schema_file and other_name here\n")
    assert "<em>" not in html


def test_resolve_transcript_path_normalizes_dot_and_double_slash():
    mod = _load_export_module()
    expected = REPO_ROOT / "courtroom" / "transcripts" / "a.md"
    assert mod.resolve_transcript_path("./courtroom/transcripts/a.md") == expected
    assert mod.resolve_transcript_path("courtroom//transcripts/a.md") == expected
    assert mod.resolve_transcript_path("transcripts/a.md") == expected


def test_personality_styling_skips_tags_and_code():
    mod = _load_export_module()
    html = '<p>The ARCHITECT voted NO.</p><pre><code class="language-NO">NO = 1</code></pre><code>YES</code>'
    out = mod.apply_personality_styling(html)
    assert '<span class="p-architect">ARCHITECT</span>' in out
    assert '<span class="vote-no">NO</span>.' in out
    assert '<pre><code class="language-NO">NO = 1</code></pre>' in out
    assert "<code>YES</code>" in out


def test_link_urls_survive_emphasis_passes():
    mod = _load_export_module()
    html = mod.md_to_html("See [the docs](https://host/_foo_/**bar**) and _this_.\n")
    assert '<a href="https://host/_foo_/**bar**">the docs</a>' in html
    assert "<em>this</em>" in html

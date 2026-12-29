"""Guards for the repository's presentation: links, archived personas and published figures."""

from __future__ import annotations

import json
import re
import subprocess
import unicodedata
from pathlib import Path
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parents[1]

# Records keep their original wording; archive/ is unmaintained by design.
RECORD_PREFIXES = ("archive/", "courtroom/transcripts/", "state/", "docs/notes/", "docs/superpowers/")
RECORD_FILES = {"CHANGELOG.md", "courtroom/precedents.md"}
ARCHIVED = re.compile(r"lil[_-]?jeff|octavius|(?<![\w/.-])/aegis\b(?![\w-])|aegis_core", re.IGNORECASE)
ARCHIVE_NOTE = re.compile(r"archiv", re.IGNORECASE)


def kept_markdown() -> list[str]:
    out = subprocess.check_output(["git", "ls-files", "*.md"], cwd=ROOT, text=True).split()
    return [f for f in out if not f.startswith(RECORD_PREFIXES) and f not in RECORD_FILES and not f.startswith("posit/")]


def github_slugs(text: str) -> set[str]:
    """Anchors GitHub generates for a markdown file's headings."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    slugs: dict[str, int] = {}
    found = set()
    for heading in re.findall(r"(?m)^#{1,6}\s+(.+?)\s*#*\s*$", text):
        plain = re.sub(r"[`*_]|\[([^\]]*)\]\([^)]*\)", r"\1", heading).strip().lower()
        slug = "".join(c for c in plain if c.isalnum() or c in " -_" or unicodedata.category(c) == "Mn")
        slug = slug.replace(" ", "-")
        n = slugs.get(slug, 0)
        found.add(slug if n == 0 else f"{slug}-{n}")
        slugs[slug] = n + 1
    return found


def test_relative_links_and_anchors_in_kept_markdown_resolve() -> None:
    broken = []
    for rel in kept_markdown():
        path = ROOT / rel
        text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
        for target in re.findall(r"\]\(<?([^)\s>]+)", text):
            if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("/"):
                continue
            file_part, _, anchor = target.partition("#")
            dest = (path.parent / unquote(file_part)) if file_part else path
            if not dest.exists():
                broken.append(f"{rel} -> {target}")
            elif anchor and dest.suffix == ".md" and anchor not in github_slugs(dest.read_text(encoding="utf-8")):
                broken.append(f"{rel} -> {target} (no such heading)")
    assert not broken, "\n".join(broken)


def test_kept_docs_mention_archived_personas_only_as_archived() -> None:
    """A mention is fine on a line, paragraph or under a heading that says the persona is archived."""
    offenders = []
    for rel in kept_markdown():
        lines = (ROOT / rel).read_text(encoding="utf-8").splitlines()
        if any(ARCHIVE_NOTE.search(line) and ARCHIVED.search(line) for line in lines[:15]):
            continue  # the file opens with a note that these personas are archived
        heading, paragraph = "", []
        for no, line in enumerate(lines + [""], 1):
            if line.startswith("#"):
                heading = line
            if not line.strip() or line.lstrip().startswith(("|", "#")):
                block = "\n".join(text for _, text in paragraph)
                if not ARCHIVE_NOTE.search(block) and not ARCHIVE_NOTE.search(heading):
                    offenders += [f"{rel}:{n}: {t.strip()[:100]}" for n, t in paragraph if ARCHIVED.search(t)]
                paragraph = []
                if line.lstrip().startswith("|") and ARCHIVED.search(line) and not ARCHIVE_NOTE.search(line + heading):
                    offenders.append(f"{rel}:{no}: {line.strip()[:100]}")
                continue
            paragraph.append((no, line))
    assert not offenders, "\n".join(offenders)


@pytest.mark.parametrize("feasibility", ["F3", "F4", "F5"])
def test_runner_prompt_does_not_route_to_archived_personas(feasibility: str) -> None:
    from litigation.prompts.assembler import build_deliberation_prompts

    system, user = build_deliberation_prompts("Pick a queue", feasibility)
    prompt = system + user
    assert not re.search(r"lil[_-]?jeff|octavius", prompt, re.IGNORECASE)
    # Root-level paths that no longer exist (archive/companions/... is fine).
    assert not re.search(r"(?<![\w/])(aegis_core|octavius_core|wiki)/|\.cursor/agents/aegis-protocol\.md", prompt)


def test_path_mentions_in_runtime_code_exist() -> None:
    """Paths printed or documented by the runtime code name files that exist."""
    files = ["courtroom/reporter.py", "litigation/run.py", "litigation/prompts/loader.py",
             "courtroom/portal/generate_manifest.py", "courtroom/case-registry.yaml", "scripts/build_portfolio_data.py"]
    missing = []
    for rel in files:
        for token in re.findall(r"(?<![\w/.-])((?:[\w-]+/)+[\w.-]+\.md)\b", (ROOT / rel).read_text(encoding="utf-8")):
            if not (ROOT / token).exists() and "transcripts/" not in token:
                missing.append(f"{rel}: {token}")
    assert not missing, "\n".join(missing)


def test_case_study_record_row_matches_export() -> None:
    record = json.loads((ROOT / "portfolio/data/morningstar.json").read_text(encoding="utf-8"))["stats"]["record"]
    study = (ROOT / "portfolio/case-study.md").read_text(encoding="utf-8")
    kinds = record["by_type"]
    expected = (f"{record['documents']} ({kinds['deliberation']} deliberations, "
                f"{kinds['special_inquiry']} special inquir")
    assert expected in study


REMOVED_PERSONA = "Uncle " + "Ruckus"  # split so this file does not match itself


def test_removed_spectator_persona_appears_nowhere_in_the_repository() -> None:
    out = subprocess.run(["git", "grep", "-nIi", REMOVED_PERSONA.split()[1], "--", ".", ":!tests/test_repo_presentation.py"],
                         cwd=ROOT, capture_output=True, text=True).stdout
    assert out == "", out[:2000]


@pytest.mark.parametrize("feasibility", ["F3", "F5"])
def test_runner_prompt_has_no_removed_spectator(feasibility: str) -> None:
    from litigation.prompts.assembler import build_deliberation_prompts

    system, user = build_deliberation_prompts("Pick a queue", feasibility)
    assert REMOVED_PERSONA.split()[1].lower() not in (system + user).lower()

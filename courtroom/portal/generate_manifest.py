#!/usr/bin/env python3
"""
Generate a manifest of transcript .md files for the portal viewer.

Writes courtroom/portal/transcripts_manifest.json so the viewer can discover
transcripts without hardcoding KNOWN_TRANSCRIPTS. Run before serving the portal.

Usage (from project root):
    python3 courtroom/portal/generate_manifest.py
    python3 courtroom/portal/generate_manifest.py --output /tmp/manifest.json

Output: courtroom/portal/transcripts_manifest.json (default)
"""

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent  # courtroom/
TRANSCRIPTS_DIR = BASE_DIR / "transcripts"
OUTPUT_FILE = SCRIPT_DIR / "transcripts_manifest.json"


def parse_basename(basename: str):
    """Return (date_display, title) for a transcript basename."""
    # YYYY-MM-DD-topic
    if re.match(r"^\d{4}-\d{2}-\d{2}-", basename):
        date_part = basename[:10]
        title = basename[11:].replace("-", " ").title() if len(basename) > 11 else basename
        return date_part, title
    # YYYYMMDD_HHMMSS_topic
    m = re.match(r"^(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})\d{2}_(.+)$", basename)
    if m:
        date_display = f"{m.group(1)}-{m.group(2)}-{m.group(3)} {m.group(4)}:{m.group(5)}"
        title = m.group(6).replace("_", " ").title()
        return date_display, title
    return "Unknown", basename.replace("_", " ").replace("-", " ").title()


def extract_case_number(content: str) -> Optional[str]:
    """Extract case number from transcript content. Per framework/core/case-format.md: Case No.: YYYY-CATC-NNN-DDD.
    Prefer Case No.; Matter ID supported for legacy transcripts (deprecated)."""
    # Accept **Case No.:** (canonical) and **Case No.**: (legacy) forms.
    m = re.search(
        r"\*\*Case No\.(?::\*\*|\*\*:)\s*(\d{4}-[A-Z]+-\d{3}(?:-\d+)?)", content, re.I
    )
    if m:
        return m.group(1)
    m = re.search(
        r"\*\*Matter ID(?::\*\*|\*\*:)\s*(\d{4}-[A-Z]+-\d{3}(?:-\d+)?)", content, re.I
    )
    return m.group(1) if m else None


def build_manifest(transcripts_dir: Path = TRANSCRIPTS_DIR) -> dict:
    """Build the manifest dict for every transcript in ``transcripts_dir``."""
    transcripts = []
    if transcripts_dir.exists():
        for path in sorted(transcripts_dir.glob("*.md")):
            if (
                path.name.startswith(".")
                or path.name == "README.md"
                or path.name.upper().startswith("HANDOFF")
            ):
                continue
            basename = path.stem
            date_display, title = parse_basename(basename)
            case_number = extract_case_number(path.read_text(encoding="utf-8"))
            entry = {
                "filename": path.name,
                "basename": basename,
                "date": date_display,
                "title": title,
            }
            if case_number:
                entry["case_number"] = case_number
            transcripts.append(entry)
    return {
        "transcripts": transcripts,
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--transcripts-dir", type=Path, default=TRANSCRIPTS_DIR)
    parser.add_argument("--output", type=Path, default=OUTPUT_FILE)
    args = parser.parse_args(argv)

    manifest = build_manifest(args.transcripts_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(manifest['transcripts'])} transcript(s) to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

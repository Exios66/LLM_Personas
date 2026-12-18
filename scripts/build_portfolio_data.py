#!/usr/bin/env python3
"""Build portfolio-ready data from the MORNINGSTAR framework and court record.

Joins the curated precedent index (courtroom/precedents.md) with the certified
transcripts, the personality definitions, the domain expert registry and the
feasibility scale, and writes:

  portfolio/data/morningstar.json   machine-readable export for any site
  portfolio/index.html              the same data embedded in the showcase page
  portfolio/vote-ledger.svg         every recorded vote as one image, for the README

Output is deterministic (no wall-clock timestamps), so ``--check`` can verify in
CI that the committed files match the current court record.

Usage (from project root):
    python3 scripts/build_portfolio_data.py           # write files
    python3 scripts/build_portfolio_data.py --check   # exit 1 if stale
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional

import yaml

ROOT = Path(__file__).resolve().parents[1]
TRANSCRIPTS = ROOT / "courtroom" / "transcripts"
PRECEDENTS = ROOT / "courtroom" / "precedents.md"
PERSONALITIES = ROOT / "framework" / "core" / "personalities.md"
EXPERTS = ROOT / "courtroom" / "domains" / "experts.yaml"
RULES = ROOT / "courtroom" / "RULES.md"
HEARING_PROMPTS = ROOT / "litigation" / "prompts" / "user"
TESTS = ROOT / "tests"

OUT_DIR = ROOT / "portfolio"
OUT_JSON = OUT_DIR / "data" / "morningstar.json"
OUT_HTML = OUT_DIR / "index.html"
OUT_SVG = OUT_DIR / "vote-ledger.svg"
DATA_BEGIN = '<script id="morningstar-data" type="application/json">'
DATA_END = "</script>"

CASE_ID = r"\d{4}-[A-Z]+-\d{3}(?:-\d{3})?"
# Header field holding the case ID: canonical "**Case No.:**", legacy "**Case No.**:"
# and deprecated "**Matter ID:**" (grandfathered per framework/core/case-format.md).
CASE_FIELD = re.compile(
    r"\*\*(?:Case No\.|Matter ID)(?::\*\*|\*\*:)\s*(" + CASE_ID + r")"
)
# Vote table rows, with or without bold: "| **ARCHITECT** | YES | why |" or "| ARCHITECT | NO | why |"
VOTE_ROW = re.compile(
    r"^\|\s*(?:\*\*)?([A-Z_]+)(?:\*\*)?\s*\|\s*(?:\*\*)?(YES|NO|ABSTAIN|RECUSED)(?:\*\*)?\s*\|\s*(.*?)\s*\|?\s*$",
    re.MULTILINE,
)
VOTING_MEMBERS = ("ARCHITECT", "ENGINEER", "DEBUGGER", "PROPHET", "COUNSEL")


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #


def _clean(text: str) -> str:
    """Strip markdown emphasis/backticks and collapse whitespace."""
    text = re.sub(r"[*`]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def _md_table(block: str) -> List[List[str]]:
    rows = []
    for line in block.splitlines():
        line = line.strip()
        if not (line.startswith("|") and line.endswith("|")):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return rows


def _section(text: str, heading: str) -> str:
    """Return the body under a markdown heading up to the next heading of same/higher level."""
    m = re.search(rf"^(#+)\s+{re.escape(heading)}[^\n]*$", text, re.MULTILINE)
    if not m:
        raise ValueError(f"heading not found: {heading}")
    level = len(m.group(1))
    rest = text[m.end():]
    nxt = re.search(rf"^#{{1,{level}}}\s", rest, re.MULTILINE)
    return rest[: nxt.start()] if nxt else rest


def _vote_tuple(vote: str) -> Optional[Dict[str, int]]:
    m = re.match(r"(\d+)-(\d+)-(\d+)", vote)
    if not m:
        return None
    yes, no, abstain = (int(x) for x in m.groups())
    return {"yes": yes, "no": no, "abstain": abstain}


# --------------------------------------------------------------------------- #
# Extractors
# --------------------------------------------------------------------------- #


def transcript_index() -> Dict[str, Path]:
    """Map case ID -> transcript path.

    Legacy transcripts carry short IDs (``2026-ARCH-002``) for what the precedent
    index records as ``2026-ARCH-002-001``. A short ID is only used when exactly
    one transcript carries it, so reused legacy IDs (five records share
    ``2026-DEL-001``) are never guessed at.
    """
    found: Dict[str, List[Path]] = {}
    for path in sorted(TRANSCRIPTS.glob("*.md")):
        if path.name.upper().startswith("HANDOFF"):
            continue
        m = CASE_FIELD.search(path.read_text(encoding="utf-8")[:1500])
        if m:
            found.setdefault(m.group(1), []).append(path)
    index: Dict[str, Path] = {}
    for case_id, paths in found.items():
        if len(paths) != 1:
            continue
        full = case_id if case_id.count("-") == 3 else f"{case_id}-001"
        index.setdefault(full, paths[0])
    return index


def _vote_tables(text: str) -> List[List[dict]]:
    """Group vote rows into tables (rows on consecutive lines form one table)."""
    tables: List[List[dict]] = []
    last_line = -2
    for m in VOTE_ROW.finditer(text):
        line = text.count("\n", 0, m.start())
        if line != last_line + 1:
            tables.append([])
        last_line = line
        member, vote, rationale = m.groups()
        if all(v["member"] != member for v in tables[-1]):
            tables[-1].append({"member": member, "vote": vote, "rationale": _clean(rationale.rstrip("|"))})
    return tables


def _count(votes: List[dict], bench_trial: bool) -> Dict[str, int]:
    counts = {"yes": 0, "no": 0, "abstain": 0}
    for v in votes:
        key = v["vote"].lower()
        if key in counts:
            counts[key] += 2 if (bench_trial and v["member"] == "JUDGE") else 1
    return counts


def pick_votes(text: str, tally: Optional[Dict[str, int]]) -> tuple:
    """Return (votes, matches_tally): the vote table reproducing the recorded tally,
    else the last table. Bench trials weight the Judge's vote x2 (RULES.md)."""
    tables = _vote_tables(text)
    if not tables:
        return [], None
    bench = "BENCH TRIAL" in text.upper()
    if tally:
        for table in reversed(tables):
            if _count(table, bench) == tally:
                return table, True
    return tables[-1], False if tally else None


def hail_mary(text: str, limit: int = 420) -> Optional[str]:
    """The Prophet's Hail-Mary argument (Phase 4), trimmed to a sentence boundary."""
    m = re.search(r"^#+\s+(?:PHASE\s+\d+:\s*)?HAIL-MARY[^\n]*$", text, re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    body = re.split(r"^(?:---|#)", text[m.end():], maxsplit=1, flags=re.MULTILINE)[0]
    body = re.sub(r"\*\*(?:MORNINGSTAR::)?PROPHET[^*]*\*\*:?", "", body)
    body = re.sub(r"^[“\"]?Objection\. We are thinking too small\.[”\"]?", "", body.strip())
    body = _clean(body)
    if not body:
        return None
    if len(body) <= limit:
        return body
    cut = body[:limit]
    end = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
    return (cut[: end + 1] if end > limit // 2 else cut.rstrip() + "…")


def transcript_details(path: Path, tally: Optional[Dict[str, int]] = None) -> dict:
    text = path.read_text(encoding="utf-8")
    head = text[:2500]

    def field(name: str) -> Optional[str]:
        m = re.search(rf"\*\*{name}:?\*\*:?\s*(.+)", head)
        return _clean(m.group(1)) if m else None

    title = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    votes, matches = pick_votes(text, tally)

    phases = [
        _clean(p).title()
        for p in re.findall(r"^##\s+PHASE\s+\d+:\s*(.+)$", text, re.MULTILINE)
    ]
    feas = field("Feasibility")
    return {
        "transcript": path.name,
        "title": _clean(title.group(1)) if title else path.stem,
        "feasibility": (re.search(r"F[0-5]", feas).group(0) if feas and re.search(r"F[0-5]", feas) else None),
        "specialists": field("Seated Specialists"),
        "witnesses": field("Expert Witnesses"),
        "phases": phases,
        "votes": votes,
        "votes_match_tally": matches,
        "hail_mary": hail_mary(text),
        "words": len(text.split()),
    }


def rulings() -> List[dict]:
    body = _section(PRECEDENTS.read_text(encoding="utf-8"), "Master Index")
    rows = _md_table(body)
    header, data = rows[0], rows[1:]
    keys = [h.lower() for h in header]
    tindex = transcript_index()
    out = []
    for cells in data:
        row = dict(zip(keys, (_clean(c) for c in cells)))
        case_id = row["case id"]
        entry = {
            "case_id": case_id,
            "category": case_id.split("-")[1],
            "date": row["date"],
            "matter": row["matter"],
            "ruling": row["ruling"],
            "vote": row["vote"],
            "tally": _vote_tuple(row["vote"]),
            "implications": row["implications"],
            "status": row["status"],
        }
        path = tindex.get(case_id)
        if path:
            entry.update(transcript_details(path, entry["tally"]))
        out.append(entry)
    out.sort(key=lambda r: (r["date"], r["case_id"]))
    return out


def personalities() -> List[dict]:
    text = PERSONALITIES.read_text(encoding="utf-8")
    members = []
    for m in re.finditer(r"^## \d+\.\s+(.+)$", text, re.MULTILINE):
        heading = m.group(1).strip()
        body = text[m.end(): text.find("\n## ", m.end())]
        try:
            identity = dict(
                (_clean(r[0]), _clean(r[1])) for r in _md_table(_section(body, "Identity")) if len(r) >= 2
            )
        except ValueError:
            continue
        identity.pop("Attribute", None)
        failure = re.search(r"### Failure Mode\s+\*\*(.+?)\*\*\s*[—-]\s*(.+)", body)
        questions = (
            re.findall(r"^- \"(.+?)\"", _section(body, "Signature Questions"), re.MULTILINE)
            if "### Signature Questions" in body
            else []
        )
        key = heading.split("::")[-1].split(" (")[0].strip().upper() if "::" in heading else None
        members.append(
            {
                "key": key,
                "name": re.sub(r"^MORNINGSTAR::", "", heading),
                "voice": identity.get("Voice"),
                "role": identity.get("Role") or identity.get("Bias"),
                "voting_power": identity.get("Voting Power"),
                "key_phrase": (identity.get("Key Phrase") or "").strip('"“”') or None,
                "failure_mode": _clean(failure.group(1)) if failure else None,
                "signature_questions": questions[:3],
            }
        )
    return members


def domains() -> List[dict]:
    merged: dict = {}
    for doc in yaml.safe_load_all(EXPERTS.read_text(encoding="utf-8")):
        if isinstance(doc, dict):
            merged.update(doc)
    out = []
    for key, spec in merged.items():
        if key.startswith("_") or not isinstance(spec, dict):
            continue
        out.append(
            {
                "key": key,
                "name": spec.get("name", key),
                "available_as": spec.get("available_as", []),
                "scope": _clean(spec.get("scope", "")),
                "voice": spec.get("voice"),
            }
        )
    return sorted(out, key=lambda d: d["key"])


def feasibility_scale() -> List[dict]:
    rows = _md_table(_section(RULES.read_text(encoding="utf-8"), "1.3 Feasibility Classifications"))
    return [
        {"level": r[0], "name": r[1], "description": r[2], "deliberation": _clean(r[3])}
        for r in rows[1:]
    ]


def hearing_types() -> List[str]:
    return sorted(p.stem.replace("_", " ").title() for p in HEARING_PROMPTS.glob("*.md"))


def record_summary() -> dict:
    files = [p for p in TRANSCRIPTS.glob("*.md") if not p.name.startswith(".")]
    kinds = {"deliberation": 0, "special_inquiry": 0, "handoff": 0}
    words = 0
    for p in files:
        words += len(p.read_text(encoding="utf-8").split())
        if p.name.upper().startswith("HANDOFF"):
            kinds["handoff"] += 1
        elif "special_interest" in p.name:
            kinds["special_inquiry"] += 1
        else:
            kinds["deliberation"] += 1
    return {"documents": len(files), "by_type": kinds, "words": words}


def member_alignment(rs: List[dict]) -> List[dict]:
    """Per-member vote counts and how often each sided with the outcome."""
    stats: Dict[str, dict] = {}
    for r in rs:
        tally = r.get("tally")
        if not tally or not r.get("votes"):
            continue
        outcome = "YES" if tally["yes"] > tally["no"] else "NO"
        for v in r["votes"]:
            if v["member"] == "JUDGE":  # presides; votes only in bench trials / ties
                continue
            s = stats.setdefault(v["member"], {"member": v["member"], "YES": 0, "NO": 0, "ABSTAIN": 0, "RECUSED": 0, "with_outcome": 0, "cast": 0})
            s[v["vote"]] += 1
            if v["vote"] in ("YES", "NO"):
                s["cast"] += 1
                s["with_outcome"] += int(v["vote"] == outcome)
    order = {m: i for i, m in enumerate(VOTING_MEMBERS)}
    return sorted(stats.values(), key=lambda s: (order.get(s["member"], 99), s["member"]))


def dissents(rs: List[dict]) -> List[dict]:
    out = []
    for r in rs:
        tally = r.get("tally")
        if not tally:
            continue
        outcome = "YES" if tally["yes"] > tally["no"] else "NO"
        for v in r.get("votes", []):
            if v["vote"] in ("YES", "NO") and v["vote"] != outcome:
                out.append({"case_id": r["case_id"], "matter": r["matter"], "member": v["member"], "vote": v["vote"], "rationale": v["rationale"]})
    return out


def _tracked_files(pattern: str) -> List[Path]:
    """Repository files tracked by git (ignores local venvs and build output).

    Falls back to a filesystem scan that skips hidden, venv and build dirs when
    git is unavailable (e.g. an exported tarball).
    """
    import subprocess

    try:
        out = subprocess.run(
            ["git", "ls-files", "-z", "--", pattern],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout
        return sorted(ROOT / f for f in out.split("\0") if f and (ROOT / f).is_file())
    except (OSError, subprocess.CalledProcessError):
        skip = {"build", "dist", "venv", "env", "node_modules", "site-packages"}
        return sorted(
            p for p in ROOT.rglob(pattern)
            if not any(part in skip or part.startswith(".") for part in p.relative_to(ROOT).parts)
        )


def engineering() -> dict:
    test_count = sum(
        len(re.findall(r"^def test_", p.read_text(encoding="utf-8"), re.MULTILINE))
        for p in TESTS.glob("test_*.py")
    )
    py_files = [p for p in _tracked_files("*.py") if p.relative_to(ROOT).parts[0] not in {"tests", "posit"}]
    loc = sum(len(p.read_text(encoding="utf-8").splitlines()) for p in py_files)
    return {
        "test_functions": test_count,
        "test_modules": len(list(TESTS.glob("test_*.py"))),
        "python_modules": len(py_files),
        "python_loc": loc,
        "providers": ["Ollama", "LM Studio", "OpenRouter", "OpenAI-compatible"],
    }


def build() -> dict:
    rs = rulings()
    decided = [r for r in rs if r.get("tally")]
    # Unanimous = every vote on one side (4-0-0 adopted or 0-5-0 rejected), no abstentions.
    unanimous = [
        r for r in decided
        if r["tally"]["abstain"] == 0 and min(r["tally"]["yes"], r["tally"]["no"]) == 0
    ]
    rejected = [r for r in decided if r["tally"]["no"] > r["tally"]["yes"]]
    phases = next((r["phases"] for r in reversed(rs) if len(r.get("phases", [])) >= 8), [])
    return {
        "schema_version": 1,
        "as_of": max(r["date"] for r in rs),
        "framework": {
            "name": "MORNINGSTAR",
            "tagline": "A deliberative AI courtroom for complex technical decisions",
            "repository": "https://github.com/Exios66/LLM_Personas",
            "phases": phases,
            "feasibility_scale": feasibility_scale(),
            "hearing_types": hearing_types(),
        },
        "court": personalities(),
        "domains": domains(),
        "rulings": rs,
        "dissents": dissents(rs),
        "member_alignment": member_alignment(rs),
        "stats": {
            "rulings": len(rs),
            "voted_rulings": len(decided),
            "unanimous": len(unanimous),
            "split": len(decided) - len(unanimous),
            "rejections": len(rejected),
            "binding": sum(1 for r in rs if r["status"].startswith("BINDING")),
            "votes_cast": sum(len(r.get("votes", [])) for r in rs),
            "domains": len(domains()),
            "record": record_summary(),
        },
        "engineering": engineering(),
    }


def render_html(data: dict, template: str) -> str:
    # Escape every "<" so no casing of </script> or <!-- in transcript text can
    # end the JSON block early; \u003c is the same character to JSON.parse.
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    start = template.index(DATA_BEGIN) + len(DATA_BEGIN)
    end = template.index(DATA_END, start)
    return template[:start] + payload + template[end:]


def _xml(text: object) -> str:
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def _fit(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 1].rstrip(" -—:") + "…"


def render_ledger_svg(data: dict) -> str:
    """Draw every recorded vote as a ledger: one row per ruling, one column per seat.

    Marks carry the class ``mark`` plus ``yes``, ``no`` or ``abstain``, and colours follow the
    viewer's light or dark preference, so the same file reads on either GitHub theme.
    """
    standing = list(VOTING_MEMBERS)
    left, seat_w, seated_w, tally_w = 336, 66, 88, 96
    width = left + seat_w * len(standing) + seated_w + tally_w
    head_h, row_h, legend_h = 44, 30, 46
    rows = data["rulings"]
    height = head_h + row_h * len(rows) + legend_h
    xs = [left + seat_w * i + seat_w / 2 for i in range(len(standing))]
    seated_x = left + seat_w * len(standing) + seated_w / 2
    tally_x = width - 16

    def mark(vote: str, cx: float, cy: float, extra: str = "") -> str:
        kind = vote.lower()
        cls = f"mark {kind}{(' ' + extra) if extra else ''}"
        if kind == "yes":
            return f'<circle class="{cls}" cx="{cx:g}" cy="{cy:g}" r="6.5"/>'
        if kind == "no":
            d = 5.5
            return (f'<path class="{cls}" d="M{cx - d:g} {cy - d:g}L{cx + d:g} {cy + d:g}M{cx + d:g} {cy - d:g}'
                    f'L{cx - d:g} {cy + d:g}"/>')
        return f'<path class="{cls}" d="M{cx - 6:g} {cy:g}H{cx + 6:g}"/>'

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" role="img" aria-labelledby="t d">',
        "<title id=\"t\">MORNINGSTAR vote ledger</title>",
        f"<desc id=\"d\">Every vote on record: {data['stats']['voted_rulings']} voted rulings and "
        f"{data['stats']['votes_cast']} votes, oldest ruling first. Filled circle is yes, cross is no, "
        "dash is an abstention, a small dot means the seat was empty. One model cast every vote.</desc>",
        "<style>",
        "svg{--paper:#F5F7FA;--ink:#16233F;--muted:#5B6680;--rule:#D6DCE6;--yes:#2B7A62;--no:#B5392F;"
        "--abstain:#8C94A8;--empty:#C9D0DC;--venus:#B8811C}",
        "@media (prefers-color-scheme:dark){svg{--paper:#0E1830;--ink:#E6EBF3;--muted:#9AA6BF;--rule:#2A3858;"
        "--yes:#5CC29F;--no:#EE7B70;--abstain:#8E99B3;--empty:#34446A;--venus:#E2B04A}}",
        "text{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;fill:var(--ink);font-size:13px}",
        ".bg{fill:var(--paper);stroke:var(--rule)}.rule{stroke:var(--rule)}.h{fill:var(--muted);font-weight:600;"
        "font-size:12px}.sub{fill:var(--muted);font-size:11px}.t{font-weight:600}.rej{fill:var(--no);font-weight:600}",
        ".yes{fill:var(--yes)}.judge{fill:var(--venus)}.no{stroke:var(--no);stroke-width:2.6;stroke-linecap:round;fill:none}",
        ".abstain{stroke:var(--abstain);stroke-width:2.6;stroke-linecap:round}.empty{fill:var(--empty)}",
        ".note{fill:var(--muted);font-style:italic;font-size:12px}",
        "</style>",
        f'<rect class="bg" x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10"/>',
        f'<text class="h" x="16" y="27">Matter</text>',
    ]
    for x, name in zip(xs, standing):
        out.append(f'<text class="h" x="{x:g}" y="27" text-anchor="middle">{name.title()}</text>')
    out.append(f'<text class="h" x="{seated_x:g}" y="27" text-anchor="middle">Seated</text>')
    out.append(f'<text class="h" x="{tally_x}" y="27" text-anchor="end">Tally</text>')
    sx = left + seat_w * len(standing)
    out.append(f'<path class="rule" d="M16 {head_h - 0.5}H{width - 16}M{sx} 12V{head_h + row_h * len(rows)}" '
               'stroke-dasharray="0" fill="none"/>')

    for i, r in enumerate(rows):
        y0 = head_h + row_h * i
        cy = y0 + row_h / 2
        label = _fit(r["matter"], 44)
        out.append(f'<text x="16" y="{cy + 4.5:g}">{_xml(label)}</text>')
        if i:
            out.append(f'<path class="rule" d="M16 {y0 - 0.5:g}H{width - 16}" opacity="0.55"/>')
        tally = r.get("tally")
        if not tally:
            out.append(f'<text class="note" x="{(left + sx) / 2:g}" y="{cy + 4:g}" text-anchor="middle">'
                       "Special inquiry: findings, no vote</text>")
            out.append(f'<text class="sub" x="{tally_x}" y="{cy + 4:g}" text-anchor="end">Findings</text>')
            continue
        by_member = {v["member"]: v["vote"] for v in r["votes"]}
        for x, name in zip(xs, standing):
            vote = by_member.get(name)
            out.append(mark(vote, x, cy) if vote else f'<circle class="empty" cx="{x:g}" cy="{cy:g}" r="2"/>')
        extra = [v for v in r["votes"] if v["member"] not in standing]
        for j, v in enumerate(extra):
            cx = seated_x + (j - (len(extra) - 1) / 2) * 18
            out.append(mark(v["vote"], cx, cy, "judge" if v["member"] == "JUDGE" else ""))
        adopted = tally["yes"] > tally["no"]
        out.append(f'<text class="t" x="{tally_x - 62}" y="{cy + 4.5:g}" text-anchor="end">'
                   f'{tally["yes"]}–{tally["no"]}–{tally["abstain"]}</text>')
        out.append(f'<text class="{"sub" if adopted else "rej"}" x="{tally_x}" y="{cy + 4.5:g}" '
                   f'text-anchor="end">{"Adopted" if adopted else "Rejected"}</text>')

    ly = head_h + row_h * len(rows) + 28
    out.append(f'<path class="rule" d="M16 {ly - 28 + 0.5}H{width - 16}"/>')
    lx = 16
    for kind, text in (("yes", "Yes"), ("no", "No"), ("abstain", "Abstained"), ("judge", "Judge, counted twice")):
        if kind == "judge":
            out.append(f'<circle class="judge" cx="{lx + 6}" cy="{ly - 4}" r="6.5"/>')
        else:
            out.append(mark(kind.upper(), lx + 6, ly - 4).replace('class="mark ', 'class="key '))
        out.append(f'<text class="sub" x="{lx + 18}" y="{ly}">{text}</text>')
        lx += 34 + len(text) * 6.4
    out.append(f'<text class="sub" x="{width - 16}" y="{ly}" text-anchor="end">One model cast every vote.</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Build MORNINGSTAR portfolio data.")
    parser.add_argument("--check", action="store_true", help="Fail if committed outputs are stale")
    args = parser.parse_args(argv)

    data = build()
    json_text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    html_text = render_html(data, OUT_HTML.read_text(encoding="utf-8"))
    svg_text = render_ledger_svg(data)

    if args.check:
        stale = [
            str(p.relative_to(ROOT))
            for p, want in ((OUT_JSON, json_text), (OUT_HTML, html_text), (OUT_SVG, svg_text))
            if not p.exists() or p.read_text(encoding="utf-8") != want
        ]
        if stale:
            print("Stale portfolio output (run scripts/build_portfolio_data.py): " + ", ".join(stale), file=sys.stderr)
            return 1
        print("Portfolio data is current.")
        return 0

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json_text, encoding="utf-8")
    OUT_HTML.write_text(html_text, encoding="utf-8")
    OUT_SVG.write_text(svg_text, encoding="utf-8")
    s = data["stats"]
    print(f"Wrote {OUT_JSON.relative_to(ROOT)}, {OUT_HTML.relative_to(ROOT)} and {OUT_SVG.relative_to(ROOT)}: "
          f"{s['rulings']} rulings, {s['votes_cast']} recorded votes, {s['domains']} domains")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

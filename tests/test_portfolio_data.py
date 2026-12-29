"""Portfolio export must faithfully reflect the court record."""

from __future__ import annotations

import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "build_portfolio_data", REPO_ROOT / "scripts" / "build_portfolio_data.py"
)
assert _spec and _spec.loader
bpd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bpd)


def test_every_voted_ruling_has_votes_matching_its_recorded_tally() -> None:
    data = bpd.build()
    for ruling in data["rulings"]:
        if ruling["tally"]:
            assert ruling.get("transcript"), f"{ruling['case_id']} has no linked transcript"
            assert ruling["votes_match_tally"] is True, ruling["case_id"]


def test_stats_are_internally_consistent() -> None:
    data = bpd.build()
    stats = data["stats"]
    assert stats["rulings"] == len(data["rulings"])
    assert stats["unanimous"] + stats["split"] == stats["voted_rulings"]
    assert stats["domains"] == len(data["domains"]) >= 27
    assert [r["level"] for r in data["framework"]["feasibility_scale"]] == [f"F{i}" for i in range(6)]


def test_ambiguous_legacy_case_ids_are_not_linked() -> None:
    # Five legacy records reuse 2026-DEL-001; none may be attributed to a ruling.
    assert "2026-DEL-001-001" not in bpd.transcript_index()


def test_committed_portfolio_output_is_current() -> None:
    assert bpd.main(["--check"]) == 0


def test_unanimous_rejection_counts_as_unanimous(monkeypatch) -> None:
    rows = [
        {"case_id": "X-1", "date": "2026-01-01", "status": "BINDING", "tally": {"yes": 0, "no": 5, "abstain": 0}, "votes": []},
        {"case_id": "X-2", "date": "2026-01-02", "status": "BINDING", "tally": {"yes": 4, "no": 0, "abstain": 0}, "votes": []},
        {"case_id": "X-3", "date": "2026-01-03", "status": "BINDING", "tally": {"yes": 1, "no": 4, "abstain": 0}, "votes": []},
    ]
    monkeypatch.setattr(bpd, "rulings", lambda: rows)
    stats = bpd.build()["stats"]
    assert (stats["unanimous"], stats["split"]) == (2, 1)


def test_render_html_neutralises_script_breakouts() -> None:
    template = '<script id="morningstar-data" type="application/json">{}</script>'
    out = bpd.render_html({"t": "</SCRIPT><script>alert(1)</script><!--"}, template)
    body = out[len('<script id="morningstar-data" type="application/json">'):-len("</script>")]
    assert "<" not in body
    import json
    assert json.loads(body)["t"] == "</SCRIPT><script>alert(1)</script><!--"


def test_vote_ledger_svg_draws_one_mark_per_recorded_vote() -> None:
    import xml.etree.ElementTree as ET

    data = bpd.build()
    svg = bpd.render_ledger_svg(data)
    root = ET.fromstring(svg)
    ns = {"s": "http://www.w3.org/2000/svg"}
    assert root.find("s:title", ns) is not None and root.find("s:desc", ns) is not None
    marks = [el for el in root.iter() if "mark" in (el.get("class") or "").split()]
    assert len(marks) == sum(len(r["votes"]) for r in data["rulings"]) == data["stats"]["votes_cast"]
    for kind in ("yes", "no", "abstain"):
        want = sum(1 for r in data["rulings"] for v in r["votes"] if v["vote"].lower() == kind)
        assert sum(1 for m in marks if kind in m.get("class", "").split()) == want


def test_vote_ledger_svg_escapes_matter_text(monkeypatch) -> None:
    import xml.etree.ElementTree as ET

    data = bpd.build()
    data["rulings"][0]["matter"] = 'Tags <b> & "quotes"'
    ET.fromstring(bpd.render_ledger_svg(data))

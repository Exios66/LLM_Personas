"""Guard against the F0 naming conflict (issue #128).

RULES.md and MFAF.md are both loaded into the litigation system prompt, so the
F0-F5 labels must agree everywhere the scale is defined.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CANONICAL = {
    "F0": "Trivial",
    "F1": "Simple",
    "F2": "Moderate",
    "F3": "Complex",
    "F4": "Critical",
    "F5": "Existential",
}
SCALE_DOCS = [
    "courtroom/RULES.md",
    "framework/core/MFAF.md",
    "README.md",
    "MODELCARD.md",
    "framework/checklists/judge-morningstar.md",
    "wiki/Command-Reference.md",
]
# Every label ever used for a feasibility level, including the retired MFAF ones.
LABEL_WORDS = set(CANONICAL.values()) | {
    "Infrastructural", "Significant", "Severe", "Catastrophic",
}
ROW = re.compile(r"^\|\s*\**(F[0-5])\**\s*\|\s*([A-Za-z]+)", re.MULTILINE)


def test_feasibility_labels_agree_across_documents() -> None:
    for rel in SCALE_DOCS:
        text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        rows = ROW.findall(text)
        assert rows, f"no feasibility table found in {rel}"
        for level, label in rows:
            if label not in LABEL_WORDS:  # other tables keyed by level (docs, actions)
                continue
            assert label == CANONICAL[level], f"{rel}: {level} labelled {label!r}"


def test_mfaf_infrastructural_category_uses_fx_tag() -> None:
    text = (REPO_ROOT / "framework" / "core" / "MFAF.md").read_text(encoding="utf-8")
    assert "| **FX** | Infrastructural" in text
    assert "| **F0** | Infrastructural" not in text


def test_litigation_ui_matches_canonical_labels() -> None:
    text = (REPO_ROOT / "litigation" / "ui.py").read_text(encoding="utf-8")
    for level, label in CANONICAL.items():
        assert f'("{level}", "{label}' in text

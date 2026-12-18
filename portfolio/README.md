# Portfolio artifacts

Display-ready material drawn from the MORNINGSTAR framework and its court record.

| File | What it is | How to use it |
|------|------------|---------------|
| [`index.html`](index.html) | The court record page, published at [exios66.github.io/LLM_Personas](https://exios66.github.io/LLM_Personas/): the vote ledger, the procedure, every ruling with each vote's reason, the bench, dissents and the expert registry. Light and dark themes. | Self-contained (data embedded). Copy it to any static host or embed it in an `<iframe>`. Only external requests are Google Fonts. |
| [`vote-ledger.svg`](vote-ledger.svg) | Every recorded vote as one image: a row per ruling, a column per seat. Follows the viewer's light or dark preference. | Used in the repository README. |
| [`data/morningstar.json`](data/morningstar.json) | The same data as JSON (schema below). | Feed your own portfolio components. |
| [`case-study.md`](case-study.md) | Written case study: problem, approach, findings from the record, engineering. | Paste into a portfolio CMS or render as a page. |

## Regenerating

`index.html`, `vote-ledger.svg` and `data/morningstar.json` are generated. After a new
ruling, a precedent update or a test change:

```bash
python3 scripts/build_portfolio_data.py          # rewrite outputs
python3 scripts/build_portfolio_data.py --check  # CI: fail if stale
```

Edit the page's markup and styles in `index.html` freely; the build only
replaces the contents of `<script id="morningstar-data">`.

## Sources and joins

| Field | Source |
|-------|--------|
| `rulings[]` | `courtroom/precedents.md` master index, joined to the transcript carrying the same Case No. (legacy short IDs accepted only when unique) |
| `rulings[].votes` | The transcript vote table that reproduces the recorded tally (Judge ×2 in bench trials); `votes_match_tally` reports the check |
| `rulings[].hail_mary` | The Prophet's Hail-Mary phase, trimmed |
| `court[]` | `framework/core/personalities.md` identity tables |
| `domains[]` | `courtroom/domains/experts.yaml` |
| `framework.feasibility_scale` | `courtroom/RULES.md` §1.3 |
| `dissents[]`, `member_alignment[]`, `stats` | Derived from the above |
| `engineering` | Counted from the repository |

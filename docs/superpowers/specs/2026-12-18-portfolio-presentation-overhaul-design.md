# Portfolio presentation overhaul — design

**Date:** 2026-12-18 · **Status:** approved

## Intent

The repository is linked from the owner's portfolio site (case study at
`exios66.github.io/resume/projects/llm-personas.html`). A visitor arriving from there should grasp the project in
about 30 seconds and find a tidy repository behind it, on par with the owner's other featured repositories
(Neuron Atlas / `LLM_Viz`, `claims-desk-mcp`, `llm-island`). Today the README is ~680 lines of an old manual, the
docs exist three times, and the root has 21 folders including leftovers.

## Goals

- A README of roughly 150–200 lines in the style of the sibling repositories: one-line pitch, badges and
  case-study link, an at-a-glance table, a procedure diagram, one real ruling, quick start, a short repository
  tree, honest limits, links into `docs/`.
- One manual: `docs/`. The in-repo `wiki/` copy goes; generated `posit/site/` is no longer committed (the publish
  script builds it).
- Root trimmed to ~13 entries. Markdown court definition (`core/`, `checklists/`, `templates/`, `reference_files/`,
  `references/`) merges into `framework/`; `index.html` and `backend/` move into `web/`.
- Off-topic material moved into `archive/` (owner's decision): companion personas (LIL_JEFF, OCTAVIUS, Aegis) and
  non-technical transcripts (political/special-interest inquiries, taxation, death-penalty pieces).
- GitHub "About" panel (description, homepage → case study, topics) and `pyproject.toml` metadata corrected.

## Non-goals

- No change to runner, executive or portal behaviour. Python packages (`litigation`, `courtroom`, `executive`,
  `agents`) stay where they are; no `src/` layout.
- No new claims. Wording stays consistent with the case study: a design exploration, not evaluated; one model
  plays the whole court.

## Anti-goals

- Breaking tests, CI, the portfolio export check, or the prompt assembler's file lookup.
- Changing the 13 rulings in `portfolio/data/morningstar.json` (all are technical and stay in place).

## Approaches considered

1. **README rewrite only.** Cheap, but leaves the cluttered root and triplicated docs that visitors still see.
2. **README + docs consolidation + root restructure, Python packages untouched (chosen).** Fixes what a visitor
   sees with path updates confined to markdown, the prompt source map, a few scripts and tests.
3. **Full repackage into `src/`.** Most conventional, but touches imports, packaging and CI for no visible gain.

## Left to the builder

Exact README wording, which `docs/` pages to merge or retire, the archive's internal layout and README, and the
new GitHub topics. Delivered as one PR from `docs/portfolio-overhaul`.

# Portfolio Presentation Overhaul Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the repository read as a clean portfolio piece: short README, one manual, trimmed root, off-topic material archived.

**Architecture:** File moves with `git mv` (history preserved), path updates confined to the prompt source map, two
scripts, three tests and markdown links. A throwaway link checker proves no relative link breaks.

**Tech Stack:** Markdown, Python 3.9+ (pytest), Quarto publish script, `gh`.

**Spec:** `docs/superpowers/specs/2026-12-18-portfolio-presentation-overhaul-design.md`

## Global Constraints

- Python packages `litigation/`, `courtroom/`, `executive/`, `agents/` do not move.
- `portfolio/data/morningstar.json` keeps 13 rulings, 12 voted, 8 unanimous, 4 split, 1 rejection (`stats`).
- Wording matches the case study: "a design exploration, not evaluated"; one model plays the whole court in one call.
- `python -m pytest -q` and `python scripts/build_portfolio_data.py --check` pass after every task.
- Off-topic material is moved to `archive/`, not deleted.

## Review Focus

- `checklists/aegis-protocol.md` is loaded by the runner at F4+ (`litigation/prompts/sources.py`): it is court
  framework, not companion material, and must stay → Task 1 asserts it still resolves.
- `repo_root()` finds the checkout via a sentinel file; moving `core/` breaks lookup from an installed run → Task 2 test.
- Relative markdown links in kept files (README, docs, `.cursor/agents`, courtroom docs) → link check in every task.
- `scripts/build_posit_site_pages.py` reads `wiki/` and `core/`; once `posit/site/` is untracked it must still
  build → Task 4 runs it.
- The two transcripts in the court record that mention Aegis/Xenon (`2026-02-15-aegis-protocol-investigation.md`,
  `2026-02-15-contempt-hearing-xenon.md`) stay → Task 1 export check.

Link check used throughout (throwaway, run from repo root; excludes `archive/` and `posit/`):

```bash
python3 - <<'PY'
import re, subprocess, pathlib, urllib.parse
bad = []
for f in subprocess.check_output(["git","ls-files","*.md"], text=True).split():
    if f.startswith(("archive/","posit/","docs/superpowers/")): continue
    for m in re.finditer(r"\]\(([^)#\s]+)", pathlib.Path(f).read_text(encoding="utf-8", errors="ignore")):
        t = urllib.parse.unquote(m.group(1))
        if re.match(r"[a-z]+:", t) or t.startswith("/"): continue
        if not (pathlib.Path(f).parent / t).exists(): bad.append(f"{f} -> {t}")
print(len(bad)); print("\n".join(bad))
PY
```

Step 0: record the baseline count on `main`; no task may raise it, and Task 6 brings it to 0.

---

### Task 1: Archive off-topic material

**Files:**
- Create: `archive/README.md` (what is here, why it is out of the main tree, that it is unmaintained)
- Move to `archive/companions/`: `agents/{lil-jeff,octavius,aegis-protocol}.md`, `.cursor/agents/{lil-jeff,octavius,aegis-protocol}.md` (as `cursor-*.md`), `agents/skills/{lil-jeff,octavius,aegis}-*.md`, `agents/protocols/aegis-escalation.md`, `agents/templates/{aegis-escalation,escalation-lil-jeff-to-morningstar,executive-summary-octavius}.md`, `checklists/{octavius,critibot-review}.md`, `aegis_core/`, `octavius_core/`, `docs/LIL_JEFF_AUDIT_REPO_2026-02-17.md`, `wiki/Companion-Personas.md`, `wiki/Aegis-Protocol.md`
- Move to `archive/transcripts/`: the 6 `*_special_interest_*` files other than `agentic_cyber_attribution`, `2026-02-17-ddeath-penalty.md`, `2026-02-17-in-a-thought-experiment-*.md`, `2026-02-17-the-current-united-states-taxation-model.md`, `HANDOFF-2026-LIL-JEFF-AUDIT.md`
- Delete: `octavius_summaries/` (empty), `docs/Customizing Agents in CrewAI - crewAI.md` (saved third-party page)
- Modify: `courtroom/portal/transcripts_manifest.json` (regenerate), `portfolio/` (regenerate), references in kept files

- [ ] Run `python courtroom/portal/generate_manifest.py` and `python scripts/build_portfolio_data.py`.
- [ ] Assert stats unchanged: `python3 -c "import json;s=json.load(open('portfolio/data/morningstar.json'))['stats'];assert (s['rulings'],s['voted_rulings'],s['unanimous'],s['split'],s['rejections'])==(13,12,8,4,1),s"`
- [ ] Assert the F4 checklist still resolves: `python3 -c "from litigation.prompts import sources;assert sources.SOURCES['checklist_aegis']().is_file()"`
- [ ] Fix links/mentions in kept files that point into moved paths (grep `lil-jeff|octavius|aegis_core|LIL_JEFF`); kept docs mention companions once, linking `archive/`.
- [ ] pytest, export `--check`, link check; commit `chore: move companion personas and off-topic transcripts to archive/`.

### Task 2: Consolidate the markdown court definition into `framework/`

**Files:**
- Move: `core/ → framework/core/`, `checklists/ → framework/checklists/`, `templates/ → framework/templates/`, `reference_files/* + references/* → framework/reference/`
- Modify: `litigation/prompts/sources.py` (`core_path`, `checklist_path`, `template_path` → `framework/…`; `repo_root()` sentinel `framework/core/MFAF.md`, error message to match), `tests/test_prompt_assembler.py:31`, `tests/test_feasibility_scale.py:23,26,48`, `scripts/build_posit_site_pages.py`, every markdown link to the old paths (scripted `sed` over `git ls-files '*.md'`, excluding `archive/` and `posit/`)

- [ ] Change the tests first: `test_prompt_assembler.py` asserts `(sources.repo_root() / "framework" / "core" / "MFAF.md").is_file()`; `test_feasibility_scale.py` uses `framework/core/MFAF.md` and `framework/checklists/judge-morningstar.md`. Run → FAIL.
- [ ] `git mv` the folders, update `sources.py` and the posit script. Run → PASS.
- [ ] Rewrite links; link check; `python litigation/run.py --help` exits 0; commit `refactor: gather the court definition under framework/`.

### Task 3: Move the browser UI into `web/`

**Files:** Move `index.html → web/index.html`, `backend/ → web/backend/`; Modify references in `backend/README.md`, `litigation/README.md`, `MODELCARD.md`, `SECURITY.md`, `scripts/build_posit_site_pages.py` (live UI source).

- [ ] `grep -rn "index.html\|backend/"` over kept files; update each; `node --check web/backend/server.js`.
- [ ] Link check; commit `refactor: move the browser UI and proxy into web/`.

### Task 4: One manual in `docs/`; stop committing generated site

**Files:**
- Create: `docs/README.md` (index of the manual), `docs/the-court.md` (bench, voting, feasibility F0–F5, proceeding types, when to convene, domains), `docs/commands.md` (Cursor commands, `/summon`, `/seat`, vote types), from the old README sections and `wiki/{The-Court,Command-Reference,When-to-Convene,Domains-and-Experts}.md`
- Rename for consistency: `docs/ONBOARDING.md → docs/onboarding.md`, `docs/RUNBOOK.md → docs/runbook.md`
- Delete: `wiki/` (rest), `architecture-overview.md`; untrack `posit/site/` and add it to `.gitignore`
- Modify: `scripts/build_posit_site_pages.py` (sources `wiki/*` → `docs/*`; drop pages with no successor), `tests/test_feasibility_scale.py:27` (`wiki/Command-Reference.md` → `docs/commands.md`), `posit/README.md` (site is generated at publish)

- [ ] Update the test path first → FAIL; write `docs/commands.md` with the F0–F5 table the test checks → PASS.
- [ ] `python scripts/build_posit_site_pages.py` exits 0 and writes `posit/site/guide/*.md`; `git status` shows none tracked.
- [ ] Link check; commit `docs: make docs/ the single manual; generate the Posit site at publish time`.

### Task 5: Rewrite the README

**Files:** Modify `README.md` (target 150–200 lines).

Sections, in order: title + one-line pitch; badges (tests, MIT, Python 3.9+) and **Case study** link; one paragraph of
why; **At a glance** table (what it is, how it runs, court record 13/12/8, Python tests count from
`portfolio/data/morningstar.json` `engineering`, providers); **How a matter is heard** (mermaid flowchart:
matter → F-rating → F3+ deliberation → five voters argue → vote → five-part ruling → transcript); **A real ruling**
(2026-FEAT-001-001, verbatim from the case study, with the one-model caveat); **Quick start** (runner + tests, as
now); **Repository layout** (tree of the ~13 root entries, one line each); **Limits** (not evaluated, one model/one
call, executive log not wired into the runner, browser direct mode keeps key in `localStorage`); **Documentation**
(links into `docs/`, `portfolio/`, `archive/`); **License**.

- [ ] Every number matches `portfolio/data/morningstar.json`; link check; `wc -l README.md` ≤ 200; commit `docs: rewrite the README for the portfolio`.

### Task 6: Metadata, changelog, final verification, PR

- [ ] `pyproject.toml`: author `Jack J. Burleson` (no email), `Homepage` → case study, add `Source` → repo; `CHANGELOG.md` entry dated 2026-12-18.
- [ ] Link check → 0; pytest; export `--check`; `npx markdownlint-cli2 README.md docs/*.md` if available; 13 visible top-level folders (`git ls-files | grep / | cut -d/ -f1 | sort -u | grep -v '^\.'`); move `requirements-posit.txt` into `posit/requirements.txt` and update the publish script and `posit/README.md`.
- [ ] Commit, push, open PR, link it in T3.
- [ ] `gh repo edit Exios66/LLM_Personas --description "<case-study one-liner>" --homepage https://exios66.github.io/resume/projects/llm-personas.html --add-topic llm,prompt-engineering,multi-agent,ollama,openrouter,decision-making`.

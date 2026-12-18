<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
    <img src="docs/assets/banner-light.svg" width="880" alt="MORNINGSTAR: a court where one language model argues every side, casts every vote and writes the ruling.">
  </picture>
</h1>

**A persona framework that makes a language model argue before it decides, and leaves a written ruling behind.**

[![Tests](https://github.com/Exios66/LLM_Personas/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Exios66/LLM_Personas/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-informational)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab)](pyproject.toml)

**Case study:** [exios66.github.io/resume/projects/llm-personas.html](https://exios66.github.io/resume/projects/llm-personas.html),
with a technical report and an appendix of every ruling. **Court record:**
[exios66.github.io/LLM_Personas](https://exios66.github.io/LLM_Personas/), every ruling, vote and dissent on one page.

MORNINGSTAR runs an engineering decision as a courtroom hearing. A matter about architecture, implementation or
debugging is rated for feasibility (F0 to F5); from F3 up it must be deliberated. Five voting personas (Architect,
Engineer, Debugger, Prophet and Counsel) argue in turn, vote under fixed rules, and the court writes a ruling in
five parts (Decision, Vote, Rationale, Risk and Dissent) and saves the transcript.

I built it because asking a model to choose between two designs usually gets a smooth answer that agrees with
whatever I leaned toward. I wanted it to argue first, and I wanted the decision to leave a record. The repository
is called LLM_Personas; MORNINGSTAR is the court inside it.

## At a glance

| | |
|---|---|
| **What it is** | A design exploration in prompt architecture. It has not been compared with a single plain prompt, so it makes no claim to better decisions. |
| **How it runs** | In the command-line runner, one model plays the whole court in one completion call: judge, voters and scribe are the same model in the same pass. Cheap and simple, but it limits what a vote can tell you. |
| **Court record** | 13 binding rulings (12 by vote, 1 set of findings), 8 of the 12 votes unanimous, exported to [`portfolio/data/morningstar.json`](portfolio/data/morningstar.json) and checked against the transcripts in CI. All self-reported by the same system. |
| **The bench** | A judge who breaks ties, 5 voting personas, a scribe, and 27 expert domains the court can call as witnesses or seat as voting specialists. |
| **Providers** | Ollama, LM Studio, OpenRouter, or any OpenAI-compatible endpoint. |
| **Engineering** | About 5,500 lines of Python in 33 modules; over 100 pytest tests on Python 3.9, 3.12 and 3.13; a CI check that the exported record matches the transcripts. |

## How a matter is heard

```mermaid
flowchart LR
    M[Matter] --> R{Judge rates<br/>F0 to F5}
    R -- F0 to F2 --> A[No hearing required:<br/>optional at F1, advised at F2]
    R -- F3 to F5 --> D[Five personas<br/>argue in turn]
    D --> X[Experts testify,<br/>specialists seated]
    X --> V[Vote in fixed order<br/>yes +1, no -1]
    V --> W[Five-part ruling]
    W --> T[Transcript and<br/>case number]
```

| Level | Name | Description | Deliberation |
|-------|------|-------------|--------------|
| F0 | Trivial | No meaningful decision | No |
| F1 | Simple | Clear path | Optional |
| F2 | Moderate | Multiple valid approaches | Recommended |
| F3 | Complex | Significant trade-offs | Mandatory |
| F4 | Critical | Architectural impact | Mandatory, with transcript |
| F5 | Existential | Fundamental direction change | Mandatory, with full record |

A motion passes when yes votes exceed no votes; the judge votes only to break a tie. Besides standard and
expedited deliberations there are special-interest hearings (findings, no vote) and contempt hearings. The full
procedure is in [docs/the-court.md](docs/the-court.md).

## Every vote on record

<img src="portfolio/vote-ledger.svg" width="850" alt="A ledger of all 63 recorded votes: one row per ruling, oldest first, one column per seat. Most rows are unanimous yes. The contempt hearing was rejected 1-4-0, the Prophet dissented twice and abstained once, and the Debugger cast the only other dissent.">

Each row is a ruling and each column a seat. The image is regenerated from the transcripts with the export
(`python3 scripts/build_portfolio_data.py`), and `--check` fails if it falls out of date. The
[court record page](https://exios66.github.io/LLM_Personas/) has the same ledger with every vote's reason.

## A real ruling

The first ruling of the July 2026 docket, case `2026-FEAT-001-001` (F5), word for word from
[its transcript](courtroom/transcripts/2026-07-25-agentic-production-mutation-controls.md). APMS is the Agentic
Production Mutation Standard the court voted on; HITL means a human in the loop.

```text
Decision:  Adopt APMS — default deny unsupervised production mutations; mandatory HITL + audit +
           kill switch; Level-4 runbooks narrowly capped; Sentinel optional.
Vote:      7-0-0
Rationale: Agentic speed belongs in the proposal plane; production remains an authorization plane
           with human finality for irreversible classes and dual-control for high blast radius.
Risk:      Rubber-stamp approvals and Level-4 loophole sprawl.
Dissent:   None.
```

The seven yes votes are the five personas and two seated specialists (AI/ML and Security). One model plays every
seat, so 7-0 is one model agreeing with itself. What the format does force, even when the vote says little, is a
stated risk and a recorded dissent.

## Quick start

```bash
pip install -r litigation/requirements.txt
# copy the example config unless you already have one, then pick ollama, lm_studio or openrouter
[ -e litigation/config.yaml ] || cp litigation/config.example.yaml litigation/config.yaml
python litigation/run.py "Should we split the ingest service in two?"
./litigation/launch.sh                                # or the interactive menu

pip install pytest PyYAML && python -m pytest -q      # the test suite, as CI runs it
```

Provider set-up and API keys: [`litigation/README.md`](litigation/README.md). In Cursor, open the repository and
type `/morningstar`; the commands are in [docs/commands.md](docs/commands.md).

## Repository layout

```text
agents/       Cursor agent definition, skills, protocols and task specs
archive/      retired companion personas and off-topic transcripts, kept for reference
courtroom/    rules, precedents, expert registry, case registry, transcripts, portal, reporter
docs/         the manual
executive/    hash-chained ruling log, override proofs, watchdog (a library; the runner does not call it yet)
framework/    personas, procedures, feasibility framework, checklists, templates
litigation/   command-line runner: prompt assembler, providers, transcript viewer
portfolio/    the court record exported as JSON, the vote ledger image, and the court record page
posit/        Quarto site published to Posit Connect Cloud
scripts/      export and publishing scripts
state/        session state and metrics
tests/        pytest suite
web/          browser UI and optional Express proxy
```

## Limits

- **Not evaluated.** There is no baseline comparison, so there is no evidence the court decides better than a
  plain prompt. The next step is a paired comparison.
- **One model, one call.** Unanimity from one model voting with itself is a weak signal.
- **The executive layer is not wired in.** The hash-chained log and override proofs are tested, but the runner
  does not write its transcripts to them yet.
- **The browser UI's default mode keeps your OpenRouter key in `localStorage`.** Use the proxy in
  [`web/backend/`](web/backend/README.md) to keep it on a server.

## Documentation

- [docs/](docs/README.md): getting started, the court, commands, glossary, runbook.
- [portfolio/](portfolio/README.md): the exported record and how it is rebuilt.
- [CHANGELOG.md](CHANGELOG.md), [MODELCARD.md](MODELCARD.md), [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE).

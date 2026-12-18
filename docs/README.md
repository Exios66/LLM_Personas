# MORNINGSTAR documentation

Start with [getting started](onboarding.md), then [the court](the-court.md).

## Using the court

| Page | What it covers |
|------|----------------|
| [Getting started](onboarding.md) | Three ways in: read the record, run the CLI, use the Cursor agent |
| [The court](the-court.md) | The bench, feasibility F0–F5, proceedings, voting, the five-part ruling, expert domains |
| [Commands](commands.md) | A Cursor session step by step, and every slash command |
| [Glossary](glossary.md) | Terms used across the framework |
| [Runbook](runbook.md) | Symptom → fix, for the portal, state, runner and court |
| [Edge cases](edge-cases.md) | Known limitations and expected behaviour |

## Components

| Component | Where |
|-----------|-------|
| Command-line runner (Ollama, LM Studio, OpenRouter) | [`litigation/README.md`](../litigation/README.md) |
| Court rules, precedents, expert registry, transcripts | [`courtroom/`](../courtroom/) |
| Personas, procedures, checklists, templates | [`framework/`](../framework/) |
| Hash-chained ruling log, override proofs, watchdog (library) | [`executive/README.md`](../executive/README.md) |
| Transcript portal | [`courtroom/portal/README.md`](../courtroom/portal/README.md) |
| Court reporter (transcript audit and naming) | [court-reporter.md](court-reporter.md) |
| Browser UI and Express proxy | [`web/README.md`](../web/README.md) |
| Cursor agent definitions and skills | [`agents/README.md`](../agents/README.md), [agent schema](agent-schema.md), [agent skills](agent-skills.md) |
| Exported court record and showcase page | [`portfolio/README.md`](../portfolio/README.md) |
| Posit Connect Cloud site | [`posit/README.md`](../posit/README.md) |

## Working notes

Dated investigations and briefs that fed rulings are in [`notes/`](notes/). Design documents and plans for
changes to this repository are in [`superpowers/`](superpowers/).

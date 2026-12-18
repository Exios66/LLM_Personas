# Agent Tasks

Task definitions, templates, and specs that agents can invoke or follow. Use these to standardize how agents execute common workflows (e.g. deliberation, review, verification).

## Purpose

- **Task definitions** describe what an agent should do, in what order, and with what outputs.
- **Templates** provide fill-in-the-blank flows (e.g. standard deliberation, expedited ruling).
- **Specs** can be consumed by runners or other tooling to drive agent behavior.

## Naming

- Use kebab-case for filenames: `standard-deliberation.md`, `expedited-ruling.md`.
- One logical task per file; split by agent if the same task has agent-specific variants.

## Task files

| File | Purpose |
|------|---------|
| `standard-deliberation.md` | Full deliberation: Opening, Arguments, Hail-Mary, Cross-Examination, Consultant, Vote, Ruling. |
| `expedited-deliberation.md` | Brief format: Matter, Positions (1 line each), Vote, Ruling. |

## Relation to Repo

- Repo **`framework/core/procedures.md`** defines MORNINGSTAR deliberation procedures; tasks here reference those flows.
- Repo **`framework/templates/`** holds courtroom/hearing templates: `session-start.md`, `special-interest-hearing.md`, `contempt-hearing.md`. Use for full session lifecycle and hearing-specific formats.
- **`agents/templates/`** holds agent output blocks (handoff, certification, escalation, executive summary).

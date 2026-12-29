# Archive

Material that is no longer part of MORNINGSTAR, moved out of the main tree in December 2026. It is kept for
reference and is not maintained: links inside these files may point at paths that have since moved, and nothing
in the runner, the tests or the court record reads from here.

## `companions/`

Three side personas that grew up next to the court:

- **LIL_JEFF**: an implementation agent that took handoffs from MORNINGSTAR.
- **OCTAVIUS**: a three-voice R and Quarto data-science reviewer.
- **Aegis Protocol**: a security and crisis "central authority" persona.

Their agent definitions, skills, templates, checklists, state files and an audit report are here. The one piece
the court still uses, the Aegis checklist that the runner adds to F4 and F5 prompts, stays in the framework.

## `transcripts/`

Sessions that used the court's format for subjects outside its purpose (engineering decisions): special
inquiries into political and public-affairs topics, a taxation debate, two death-penalty thought experiments and
a LIL_JEFF audit handoff. None of them is among the 13 rulings in the court record
([`portfolio/data/morningstar.json`](../portfolio/data/morningstar.json)), so moving them changed no ruling,
vote or dissent.

## `state-backups/`

Two snapshots of `state/current.md` (February and July 2026) that record the archived hearings above. The
procedure in `framework/core/procedures.md` recreates `state/backups/` when a new backup is taken.

# Commands

The court runs in two places: as a Cursor agent driven by slash commands, and as a command-line runner
([`litigation/README.md`](../litigation/README.md)). This page covers the Cursor commands.

## A session in Cursor

1. **`/morningstar`** opens a session. The court reads [`state/current.md`](../state/current.md), summarises what
   is open, and waits for a matter.
2. **Describe the matter**, for example *"REST or GraphQL for the new service?"* The judge rates it F0 to F5
   ([the court](the-court.md#feasibility)) and convenes the level of process the rating calls for.
3. **The court deliberates.** Each persona argues in a few lines, the Prophet offers a radical alternative, and
   the votes are cast.
4. **The ruling** comes back in five parts:

   ```text
   Decision:  REST API with versioned endpoints
   Vote:      4-1-0
   Rationale: Existing team expertise, client requirements
   Risk:      May limit future flexibility for complex queries
   Dissent:   Prophet advocated for tRPC (noted)
   ```

5. **`/update`** checkpoints the session; **`/end`** closes it and finalises the records. Matters rated F3 and above
   leave a transcript in [`courtroom/transcripts/`](../courtroom/transcripts/).

## Session

| Command | Effect | When |
|---------|--------|------|
| `/morningstar` | Open a session and load state | Start of a session |
| `/update` | Checkpoint the current state | Mid-session |
| `/end` | Close the session and finalise records | End of a session |

## Experts

| Command | Effect | Who may use it |
|---------|--------|----------------|
| `/summon <domain>-expert` | Call an expert witness (no vote) | Any persona or the judge |
| `/seat <domain>-specialist` | Seat a voting specialist (one vote) | The judge, F3 and above |
| `/dismiss <domain>` | Remove an expert or specialist | Anyone |
| `/sme status` | Show who is seated | Anyone |
| `/sme domains` | List the domains | Anyone |

The 27 domains are listed in [the court](the-court.md#domains-and-experts).

## Reading the record

- Browse transcripts in a browser: `./courtroom/portal/launch.sh`
  ([`courtroom/portal/README.md`](../courtroom/portal/README.md)).
- Transcripts written by the runner: `python litigation/viewer.py list`, `show` or `serve`
  ([`litigation/README.md`](../litigation/README.md#transcript-viewer-local-portal)).
- The certified record as data: [`portfolio/data/morningstar.json`](../portfolio/data/morningstar.json).

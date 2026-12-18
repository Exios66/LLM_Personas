# Agent Templates

Reusable templates for agent outputs: session state, transcript certification, handoffs, escalation, and executive summary. Full session lifecycle templates live in repo `framework/templates/`; these are agent-focused snippets and blocks.

## Layout

| Template | Used by | Purpose |
|----------|---------|---------|
| **`session-state-init.md`** | morningstar | Minimal state structure for init; full template in `framework/templates/session-start.md` |
| **`transcript-certification.md`** | morningstar | Scribe certification line and closing block |
| **`handoff-from-morningstar.md`** | morningstar | IMPLEMENTATION HANDOFF block for MORNINGSTAR → LIL_JEFF |
| **`handoff-acknowledgment.md`** | lil-jeff | LIL_JEFF acknowledgment block on receiving handoff |
| **`completion-report.md`** | lil-jeff | LIL_JEFF completion report block |

## Canonical References

- **Session start (full):** `framework/templates/session-start.md`
- **Handoff protocol (full):** `framework/core/inter-agent-protocol.md`, `agents/protocols/inter-agent-handoff.md`

Companion personas (LIL_JEFF, OCTAVIUS, Aegis) and their files were moved to [`archive/companions/`](../../archive/companions/) in December 2026.

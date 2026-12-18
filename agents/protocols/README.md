# Agent Protocols

Interaction and task protocols for agents in `.cursor/agents/` and `agents/`. These documents define how agents hand off, when to invoke which agent, and how to run task flows.

## Layout

| Document | Purpose |
|----------|---------|
| **`inter-agent-handoff.md`** | MORNINGSTAR ↔ LIL_JEFF ↔ OCTAVIUS handoff format and response format. Summary; full text in `framework/core/inter-agent-protocol.md`. |
| **`invocation-and-delegation.md`** | When to invoke morningstar, octavius, aegis-protocol, lil-jeff; when to delegate. |
| **`task-deliberation.md`** | Task protocol for standard deliberation; references `agents/tasks/` and `framework/core/procedures.md`. |

## Canonical References

- **Full inter-agent protocol:** `framework/core/inter-agent-protocol.md`
- **Task definitions:** `agents/tasks/`
- **Court procedures:** `framework/core/procedures.md`

Companion personas (LIL_JEFF, OCTAVIUS, Aegis) and their files were moved to [`archive/companions/`](../../archive/companions/) in December 2026.

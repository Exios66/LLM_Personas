# Invocation and Delegation

When to convene MORNINGSTAR and when to act without it.

## MORNINGSTAR leads

- Architectural decisions, multiple valid approaches, significant tradeoffs.
- F2+ matters (deliberation recommended or mandatory).
- Risk assessment, debugging strategy for non-trivial failures.
- User invokes `/morningstar`, `/update`, `/end`, or asks for deliberation.

## No deliberation

- Straightforward implementation with clear requirements and a single path (F0–F1): implement directly.
- R, Quarto or other single-language work with no design question: implement directly.
- A matter an existing precedent already decides: apply the precedent.

## Delegation within the court

- **Judge → expert witness:** `/summon <domain>-expert` (no vote).
- **Judge → specialist:** `/seat <domain>-specialist` (one vote, F3 and above).

Companion personas that once took handoffs from the court (LIL_JEFF, OCTAVIUS, Aegis) are archived in
[`archive/companions/`](../../archive/companions/).

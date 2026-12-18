# The court

How MORNINGSTAR hears a matter: who sits on the bench, how a matter is rated, which proceedings exist, and how
votes become a ruling. The binding text is [`courtroom/RULES.md`](../courtroom/RULES.md); this page is the
overview.

## The bench

| Seat | Role | Vote |
|------|------|------|
| **Judge** (the Honorable Lucius J. Morningstar) | Presides, rates the matter, calls the vote | Breaks ties only |
| **Architect** | Correctness and maintainability. *"This will age poorly."* | 1 |
| **Engineer** | Shipping and trade-offs. *"Can we ship this safely?"* | 1 |
| **Debugger** | Edge cases and fragility. *"What if the input is null?"* | 1 |
| **Prophet** | Radical alternatives. *"Objection. We are thinking too small."* | 1 |
| **Counsel** | Client interests and ethics, argued from evidence | 1 |
| **Scribe** | Records the proceeding, keeps state and the transcript | None |
| **Judicial consultant** | Advisory voice to the judge | None |
| **Expert witness** | Called in from a domain (below) | None |
| **Specialist** | Seated by the judge from a domain, F3 and above | 1 |

Each persona's voice, heuristics and failure modes are defined in
[`framework/core/personalities.md`](../framework/core/personalities.md). Optional non-voting commentators are in
[`courtroom/spectators.md`](../courtroom/spectators.md).

## Feasibility

The judge rates every matter before anything else. The rating sets how much process it gets.

| Level | Name | Description | Deliberation |
|-------|------|-------------|--------------|
| F0 | Trivial | No meaningful decision | No |
| F1 | Simple | Clear path | Optional |
| F2 | Moderate | Multiple valid approaches | Recommended |
| F3 | Complex | Significant trade-offs | **Mandatory** |
| F4 | Critical | Architectural impact | **Mandatory + transcript** |
| F5 | Existential | Fundamental direction change | **Mandatory + full record** |

The rating method is the Multi-Factor Assessment Framework, [`framework/core/MFAF.md`](../framework/core/MFAF.md).

### When to convene

Convene for several valid approaches with real trade-offs, architectural decisions, risky implementation choices
and non-trivial debugging strategies. Do not convene for F0 details, unambiguous instructions, matters a style
standard already covers, or anything a precedent in [`courtroom/precedents.md`](../courtroom/precedents.md)
already decides. Jurisdiction in full: [`courtroom/RULES.md`](../courtroom/RULES.md), Article I.

## Proceedings

| Type | Purpose | Outcome |
|------|---------|---------|
| **Standard deliberation** | Reach a decision | Vote and ruling |
| **Expedited deliberation** | A time-sensitive F2 matter | Vote and ruling |
| **Special interest hearing** | Establish facts and collect testimony | Findings, no vote |
| **Contempt hearing** | A respondent is charged with contempt | Vote, ruling and sanctions, or findings only |

Procedures: [`framework/core/procedures.md`](../framework/core/procedures.md). Templates:
[`special-interest-hearing.md`](../framework/templates/special-interest-hearing.md) and
[`contempt-hearing.md`](../framework/templates/contempt-hearing.md).

## Voting and the ruling

Each persona argues in turn, then votes in a fixed order.

| Vote | Meaning | Weight |
|------|---------|--------|
| `YES` | Supports the motion | +1 |
| `NO` | Opposes the motion | −1 |
| `ABSTAIN` | No position | 0 |
| `RECUSED` | Procedurally excluded | Not counted |

A motion passes when yes votes exceed no votes; the judge votes only to break a tie. Every ruling has five parts:

```text
Decision:  what the court decided
Vote:      yes-no-abstain, e.g. 4-1-0
Rationale: why
Risk:      what could go wrong with this decision
Dissent:   who disagreed and why, or "None"
```

Case numbers look like `2026-DEL-005-001` (year, category, case, deliberation); the format is in
[`framework/core/case-format.md`](../framework/core/case-format.md) and the next number is kept in
[`courtroom/case-registry.yaml`](../courtroom/case-registry.yaml).

## Domains and experts

When a matter needs expertise the bench lacks, the court can call an **expert witness** (advisory, no vote) or,
for F3 and above, the judge can seat a **specialist** (one vote). There are 27 domains:

- **Witness or specialist:** `security`, `database`, `compliance`, `infrastructure`, `performance`,
  `accessibility`, `i18n`, `cryptography`, `api_design`, `testing`, `data_privacy`, `observability`,
  `resilience`, `incident_response`, `devops`, `documentation`, `design_systems`, `frontend`, `mobile`, `ai_ml`,
  `data_engineering`, `cost`, `sustainability`, `ethics`, `qa_automation`
- **Witness only:** `ux`, `legal`

Each domain's scope, heuristics, signature questions and failure modes are in
[`courtroom/domains/experts.yaml`](../courtroom/domains/experts.yaml); how to add one is in
[`courtroom/domains/README.md`](../courtroom/domains/README.md); tie-breaking with specialists seated is in
[`framework/core/sme-framework.md`](../framework/core/sme-framework.md).

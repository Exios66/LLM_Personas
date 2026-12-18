# F4+ Specialist Pilot — Review Brief

**Status:** Review **not yet held** (verified 2026-11-29). Originally due 2026-05-18.
**New due date:** 2026-12-18 · **Docket:** Expedited Deliberation (F2), Judge MORNINGSTAR presiding
**Tracking:** GitHub issue #128

This brief collects the evidence the court needs to close out the pilot. It is
not a ruling; the court must still convene and vote.

## The pilot

Adopted in **2026-DEL-002-001** (Gap Analysis, Phase 2–4, 5-0-0, 2026-02-17) on
Prophet's motion:

> For F4+ matters that touch data, locale, or regulatory scope, the Judge shall
> consider seating at least one relevant specialist (compliance, i18n,
> performance, or data-privacy when added); a review of this pilot shall be
> scheduled within 90 days.

Defined in `framework/core/procedures.md` § F4+ Specialist Pilot.

## Evidence on the record

| Case No. | Matter | Level | Specialists seated | In pilot scope? |
|----------|--------|-------|--------------------|-----------------|
| 2026-FEAT-001-001 | Agentic production mutation controls (APMS) | F5 | AI_ML, Security | Partially — operational risk, not data/locale/regulatory |
| 2026-DEL-005-001 | Open-weight frontier export controls (SCG) | F5 | Compliance, Ethics | Yes — regulatory |
| 2026-DEL-006-001 | Agent-authored legal filings authentication (AFAP) | F4 | Compliance, Documentation | Yes — regulatory |
| 2026-SEC-003-001 | Agentic cyber attribution (special inquiry) | F5 | none recorded | Arguably — attribution evidence is data-heavy |
| 2026-DOC-001-001 | Case naming and numbering format | F4 | none | No — procedural |

Totals (`state/metrics.md`): 6 specialist seatings across 3 proceedings, none on
the SEC-003 inquiry, which the court may consider in scope; every
seated specialist voted with the majority (100%).

## Observations for the court

1. **Uptake:** The only F4+ matter inside the 90-day window was
   2026-DOC-001-001 (procedural, out of scope), so the window itself produced no
   evidence. All evidence comes from the 2026-07-25 docket, where specialists
   were seated on both clearly in-scope regulatory matters (DEL-005, DEL-006).
2. **Scope creep:** The Judge also seated specialists on out-of-scope F5
   matters (APMS). The court should decide whether to widen the rule to "all
   F4+" or keep it bounded.
3. **No dissent signal:** 100% specialist-majority alignment can mean either
   good seating or a specialist bloc that adds tokens without changing outcomes.
   No matter on record was decided differently because of a specialist vote.
4. **Missing domains:** `i18n` and `performance` — named in the rule — were
   never seated. `data_privacy` testified only as a witness.

## Questions to put to the court

- Make the pilot permanent, amend its scope, or sunset it?
- Should specialist seating be *mandatory* (not "shall consider") for F5?
- What evidence would show a specialist changed an outcome (metric to add to
  `state/metrics.md`)?

## Related overdue item

The Domain Expert Registry (`courtroom/domains/experts.yaml`,
`_metadata.next_review`) was also due 2026-05-18. Both reviews can be taken on
the same docket.

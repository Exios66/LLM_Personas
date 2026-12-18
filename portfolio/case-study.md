# MORNINGSTAR — Case Study

*A deliberative AI courtroom for complex technical decisions.*
Record current to 2026-07-25 · Source: [Exios66/LLM_Personas](https://github.com/Exios66/LLM_Personas)

> Figures in this document come from `portfolio/data/morningstar.json`, which
> `scripts/build_portfolio_data.py` regenerates from the court record. CI fails
> if the committed export drifts from the transcripts.

## The problem

A single LLM asked "should we do X?" tends to agree with the framing it was
given. It rarely argues with itself, and when it does, the disagreement is
shallow and leaves no record. For architectural and policy decisions, the
useful output is the *argument*: the strongest case on each side, the failure
modes, and a decision someone can cite later.

## The approach

MORNINGSTAR splits one model into a court of personas with deliberately
opposed instincts, then runs them through a fixed procedure that ends in a
recorded vote and a binding, citable ruling.

| Member | Bias | Documented failure mode |
|--------|------|-------------------------|
| Architect | Correctness, maintainability | Over-engineering |
| Engineer | Shipping safely | Ships too fast |
| Debugger | Edge cases, failure modes | Excessive paranoia |
| Prophet | Radical alternatives | Wastes time on moonshots |
| Counsel | The client's real interests, ethics | Over-advocacy |

The Judge (Lucius J. Morningstar) presides and breaks ties; the Scribe certifies
the transcript. Writing each persona's failure mode into its definition is what
keeps the debate honest: the others are prompted to call it out.

**Procedure.** The Judge rates the matter on a six-level feasibility scale
(F0 Trivial → F5 Existential). F0 matters are dissolved without a hearing; F3
and above require deliberation through eight phases: Opening, Witness
Testimony, Arguments, **Hail-Mary**, Cross-Examination, Consultant, Vote,
Ruling. The Hail-Mary phase is reserved for the Prophet to put the most
radical alternative on the record before anyone votes.

**Dynamic expertise.** A registry of 27 domain experts (security, data privacy,
AI/ML, compliance, ethics, incident response, …) can be summoned as witnesses
who testify and leave, or seated as voting specialists. Under the court's own
F4+ Specialist Pilot, the Judge must consider seating at least one specialist
on F4+ matters touching data, locale or regulation.

**Case law.** Each ruling gets a case number (`YYYY-CATC-NNN-DDD`, e.g.
`2026-FEAT-001-001`) allocated from a locked registry, and enters a precedent
index that later deliberations must consult and may cite or distinguish.

## What the record shows

| | |
|---|---|
| Binding rulings | 13 (12 by vote, 1 special-inquiry findings) |
| Individual votes on record | 63 |
| Unanimous / split | 8 / 4 |
| Proposals rejected | 1 (the Xenon contempt hearing, 1-4-0) |
| Court records | 20 (15 deliberations, 1 special inquiry, 4 handoffs), ~25,900 words; 9 off-topic records were moved to `archive/` in December 2026 |

**The Prophet dissents the most, and that is the point.** The Prophet sided
with the outcome on 9 of 11 votes cast and abstained once, against 12 of 12 for
the Architect and Engineer. Both of the Prophet's dissents argued for a more
radical design than the one adopted:

- *Bench Trial — 15 Expert Domains (2026-DEL-003-001, 6-1-0):* "Prefer rotating
  pool; fixed 15 without governance is incomplete."
- *Case Naming & Numbering (2026-DOC-001-001, 4-1-0):* "RFC-style or
  content-addressed better; per-category NNN is complexity."

**Lost arguments still shape rulings.** In the Gap Analysis
(2026-DEL-002-001, 5-0-0), the Prophet's Hail-Mary proposed a mandatory
specialist pilot "with teeth". The court adopted it, and it is the F4+
Specialist Pilot that seated six specialists on the July 2026 docket.

**The court can say no.** In the Xenon contempt hearing (2026-CONT-001-001)
the court voted 1-4-0 against a contempt finding, distinguishing an evasive
*style* from obstructive *conduct*. The Debugger's lone dissent ("evasion and
reframing constitute contempt by conduct") is preserved in the record.

**Hard, current topics.** The July 2026 docket took on four F4–F5 matters. Three
voted matters seated specialists: default-deny controls for agents mutating
production (APMS, 7-0-0), staged governance for open-weight frontier model
releases (SCG, 6-0-1), and authentication of agent-authored legal filings (AFAP,
7-0-0). The fourth, a non-voting special inquiry into agentic cyber-attribution,
heard expert witnesses only.

## Engineering

- **Litigation runner** (`litigation/`): assembles the full framework
  (procedures, rules, personalities, feasibility framework, expert registry,
  checklists) into a system prompt and runs a hearing against Ollama, LM Studio,
  OpenRouter or any OpenAI-compatible endpoint; saves certified transcripts with
  registry-allocated case numbers under an exclusive file lock.
- **Court Reporter and portal** (`courtroom/`): audits transcripts for
  certification and naming, generates the portal manifest, exports styled HTML.
- **Executive branch** (`executive/`): a hash-chained judicial decision log,
  HMAC-signed override proofs, quorum consensus, and a watchdog that flags
  executive actions without judicial approval or with invalid proofs.
- **Quality**: 33 Python modules, 85 test functions across 17 test modules, CI
  on Python 3.9, 3.12 and 3.13, and a CI gate that keeps this portfolio export in sync
  with the court record.

### Hardening pass (November 2026)

Before publishing this case study, the repository was audited for latent bugs.
Fixed, each with a regression test:

- Six missing commas in the OpenRouter model list had silently merged eleven
  model IDs into six, some of them nonexistent.
- The feasibility framework and the court rules defined **F0** differently, and
  both were loaded into the same prompt. The scale is now single-sourced and a
  test checks every document that defines it.
- Case-number allocation could hand out duplicates under concurrent saves and
  never persisted a missing registry; it now locks, persists and rolls over by
  year.
- The watchdog skipped verification for any action labelled "override", and
  its ruling-ID matcher was hardcoded to 2026.
- An override secret produced different HMAC keys depending on whether it came
  from the environment or the secret file.
- The portal generator would `rm -rf` any `--output` directory it was given.
- The transcript exporter mangled code blocks (`**kwargs` became bold).
- The published wheel omitted the `litigation` and `courtroom` packages.
- The test suite rewrote a committed file on every run, and two tests were
  shadowed by duplicate names and never ran.

## Artifacts

| File | Use |
|------|-----|
| `portfolio/index.html` | Self-contained showcase page (data embedded; no build step or server needed) |
| `portfolio/data/morningstar.json` | Machine-readable export of rulings, votes, dissents, personas, registry, stats |
| `portfolio/case-study.md` | This document |
| `courtroom/transcripts/` | Full certified transcripts |

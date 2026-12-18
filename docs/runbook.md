# Runbook — Troubleshooting Index

> *If X, then Y. Quick links to the right doc.*

---

## Portal & Transcripts

| Symptom | Action | Doc |
|---------|--------|-----|
| Portal won’t launch or "permission denied" | `chmod +x courtroom/portal/launch.sh`; run from project root | [courtroom/portal/README.md](../courtroom/portal/README.md) |
| No transcripts found | Ensure `.md` files exist in `courtroom/transcripts/` with naming per [framework/core/case-format.md](../framework/core/case-format.md): `YYYY-MM-DD-[matter-slug].md` or `YYYYMMDD_HHMMSS_special_interest_[subject].md` | [courtroom/portal/README.md](../courtroom/portal/README.md) |
| Viewer doesn’t list my transcript | Add the filename to `KNOWN_TRANSCRIPTS` in `courtroom/portal/viewer.html`, or use `./courtroom/portal/launch.sh` (discovers from directory) | [courtroom/portal/README.md](../courtroom/portal/README.md) |
| Export to HTML fails | Run manually: `python3 courtroom/portal/export_transcript.py courtroom/transcripts/<file>.md -o courtroom/portal/exports/<file>.html` | [courtroom/portal/README.md](../courtroom/portal/README.md) |

---

## State & Session

| Symptom | Action | Doc |
|---------|--------|-----|
| State file missing or corrupted | Restore from backup if you have one; otherwise follow recovery levels 1–4 | [framework/core/error-recovery.md](../framework/core/error-recovery.md) |
| Need to roll back a bad decision | Follow rollback protocol: document, revert state, update changelog | [framework/core/error-recovery.md](../framework/core/error-recovery.md) |
| Not sure if state is valid | Check against required sections and fields | [framework/core/state-schema.md](../framework/core/state-schema.md) |
| Want to checkpoint before a big session | Copy `state/current.md` to e.g. `state/backups/YYYY-MM-DD-current.md` | [framework/core/procedures.md](../framework/core/procedures.md) (State backup) |

---

## Court & SME

| Symptom | Action | Doc |
|---------|--------|-----|
| When should I convene vs not? | Use Dissolution Protocol: F0, pure implementation, already decided → don’t convene | [framework/core/procedures.md](../framework/core/procedures.md#when-not-to-convene-dissolution-protocol) |
| How do I summon an expert? | `/summon <domain>-expert` (Witness) or `/seat <domain>-specialist` (Judge only, F3+) | [courtroom/domains/README.md](../courtroom/domains/README.md), [framework/core/sme-framework.md](../framework/core/sme-framework.md) |
| Which agent for R/Quarto? | Use **octavius** subagent. For general code, use **lil-jeff**. For decisions, use **morningstar**. | [framework/core/inter-agent-protocol.md](../framework/core/inter-agent-protocol.md) |
| How to cite a prior ruling? | Use Case ID per [framework/core/case-format.md](../framework/core/case-format.md): `Per 2026-DEL-004-001` or `See Case 2026-DEL-004-001` | [courtroom/precedents.md](../courtroom/precedents.md#citation-format) |

---

## Definitions & Navigation

| Need | Doc |
|------|-----|
| Glossary (F0–F5, SME, Witness, etc.) | [docs/glossary.md](glossary.md) |
| Full file/dir map | [README — Repository Map](../README.md#repository-map-complete) |
| How to use this repo (daily) | [README — How to Use This Repository](../README.md#how-to-use-this-repository) |
| Known edge cases and limitations | [docs/edge-cases.md](edge-cases.md) |

---

*When in doubt, start at [README.md](../README.md) and the [Navigation Index](../README.md#navigation-index).*

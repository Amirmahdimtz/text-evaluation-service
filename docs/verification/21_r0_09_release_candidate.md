# R0-09 — Offline release candidate verification

2026-12-06 · **IN_PROGRESS / candidate only**. R0-09 independently validates the software revision, not the full R0 rental gate, live model or Production acceptance. Reference: D-021, D-022, architecture guide and implementation plan v1.2.1; authoritative recovery tracker and original 56-ID ledger.

## Candidate review

Prior main: `6275e0abe5a069d74f2e5a0166d97e65f43420a5`. The user reported successful fast-forward to this revision. The recovery diff from 47f727f includes explicit synthetic staging, quote-only V2 with V1 default, public engineering fixtures, CPU restore and bounded A/B runner. Reviewed source/config/entrypoints, security and encryption boundaries, persisted criterion consistency, CI definitions, lock and release documentation. Found a defense-in-depth gap: protected Worker could accept contradictory abstention with evidence, or an assessed novelty row from an untrusted engine despite the normal engine prohibiting those outcomes. Candidate rejects both and adds negative tests. No database schema, dependency, key or public API change. Existing historical documentation preserved; README corrected to current boundaries.

## Verification method

All nine existing eligible workflows trigger on this marker, so the complete suites run on **the same immutable candidate commit**; no simulated live inference or production credentials. Report skip reasons, and explicitly verify mandatory DB/Worker/staging/restore cases in their dedicated jobs. Stage10 adds a read-only release source audit against Git objects, bounded to base tree at 47f727f and all recovery commits since it, checking common high-confidence credential shapes, sensitive file types, unexpected binary/large entries, literal runtime credential URLs and exact 56-ID traceability with 40/16 ownership split. Scan emits only aggregate counts, no matched data. Test fixtures and CI synthetic credentials are not production secrets. This check is not a full historical scan before the recovery base, entropy scanner, independent security audit or data-classification proof; semantic confidentiality cannot be established by patterns. No confidential data intentionally used.

## Open release gates

R0-04-Q independent expert labels/private holdout unavailable; R0-05 final quality/SLO and resource decisions OPEN; R0-08 runtime/image, artifact bytes, tokenizer/host and budget approval OPEN. Product still not validated with real AI. Staging is synthetic-only, bounded text length and dedicated loopback DB, no production key lifecycle or secure destination activation. Full destination firewall/no-egress, runtime image OS CVE/license, real workload/performance/recovery and 56 original checks remain pending. A candidate source commit can pass R0-09 without resolving those distinct gates; no server acquisition or protected operation is approved. Record actual CI runs and audit limitations after observation, not in advance.

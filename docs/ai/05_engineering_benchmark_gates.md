# R0-05 — Bounded engineering benchmark gate proposal

**2026-12-06 · D-022 · PROVISIONAL_ENGINEERING_POLICY_V1**  
**Not a production SLO, expert-quality threshold, server authorization or measured result.** The owner reported no organizational samples or experts and delegated offline progress. Preserve OD-12/14 and original acceptance oracles. Independent calibration/holdout and semantic acceptance remain BLOCKED. The public development corpus can support bounded technical feasibility and diagnostic comparison, not scientific accuracy.

## 1. Required checks (no weakening of existing controls)

| Metric / assertion | Proposed engineering target | Denominator / evidence |
|---|---|---|
| Accepted backend records strictly valid | 100% | Every accepted final result; real production validator plus independent Stage03 verification; invalid response must never yield a score |
| Final fixture completeness | 78/78 per complete corpus run | 13 public cases × 6 criteria; failures and missing results count against expected set; one final record per case/criterion |
| Exact original evidence offsets | 100% of accepted spans | All evidence spans; explicit 0 <= start < end <= original length and exact Unicode substring |
| No unsupported novelty scoring | 4/4 public research cases abstain | All four final novelty records; verify application abstention without model request separately |
| Isolation / publication safety | Zero violations | Tenant-negative cases, auth negatives, confidential data/egress controls, no official score from candidate rubric; any violation halts campaign |
| Initial short feasibility raw success | 3/3 first attempts per model/contract combination | Fixed three short criteria, actual request outcomes; transport failure, timeout, incomplete or invalid contract = failed attempt |
| Short full-document raw success | 17/17 first attempts per qualifying model/contract combination | Three short cases, 6+6+5 model calls; research novelty application abstention separate |
| Public proxy agreement | Report 17 expectations: matched/mismatched/invalid-or-missing, per fixed public reference v1 | Diagnostic only; no minimum quality cutoff or gold accuracy claim |
| Stability | Report repeated status transitions, paired score deltas, coverage and missing results | Identical workload and pinned config; only assessed pairs enter score deltas, show excluded counts; repeat campaign separate |
| Expert MAE, semantic evidence relevance, unsupported factual claims, expert abstention and fairness | NOT_MEASURABLE / OD-14 OPEN | Independent labels and adjudication required; do not infer from exact quotes or AI-authored reference |

These strict feasibility targets are proposed engineering screening rules for small fixed samples, not statistical guarantees. A candidate may fail and be eliminated from further testing; keep failures in the comparison. If neither candidate qualifies, REASSESSMENT_REQUIRED. Neither passing nor failing the 17 proxy expectations is sufficient for expert acceptance.

## 2. Fixed first campaign design

Existing two-model comparison remains. Candidate model artifact revisions, licenses, tokenizer, runtime and hardware must be verified under R0-08/R1. For each of two candidates, test existing offset V1 and opt-in quote V2 separately with same source/rubric, comparable runtime/settings and explicit contract-specific prompt/schema hashes. Compare one variable at a time; no automatic fallback.

| Phase | Public input | Planned maximum inference requests |
|---|---|---:|
| A: short feasibility | SP-01 speech_clarity; ME-01 media_message_clarity; RE-01 research_academic_writing | 2 models × 2 contracts × 3 = 12 |
| B: full short documents | SP-01, ME-01, RE-01; only combinations that pass A; 17 calls per combination, 18 final records | up to 68 (separate from A) |
| C: public full corpus | All 13 documents, 78 final criteria per configuration, including long/chunked texts | NOT_FIXED: derive exact upper bound from frozen chunk plan and synthesis policy; separate approval |
| D: repetition, load, recovery | Fixed workload/length distribution after feasibility | NOT_FIXED: separate approved campaign |

A and B use one in-flight request, one attempt, no automated retries; no shared workload modification. Proposed hard per-request wall budget is **120 seconds** (engineering screening cap, not an accepted latency target). It intentionally exceeds prior 45 s deadline because valid and failed single-criterion probes approached that deadline; changing it does not prove a faster or better model. The absolute request budget for A+B is **80** calls; maximum aggregate request-wall allocation **9,600 seconds / 160 minutes** at that cap, excluding model loading, setup, shutdown and all other work. This arithmetic is an upper allocation, not predicted running time, not approved rental duration or spending. Freeze compatible provider timeout AND whole-call/campaign deadline in R0-07, not just HTTP read timeout. If config/model rejects request or a budget is exhausted, stop and retain failed/unstarted outcomes. No live execution until approvals.

For Phase C, the model request denominator differs from final record denominator: 78 final records include four deterministic novelty abstentions; chunking can require multiple requests and global criteria can abstain without model calls. Do not equate 74 non-novelty final criteria with raw request count. Compute an upper bound from exact preprocessing and per-criterion branching before authorizing C. Preserve planned, attempted, valid, failed and not-run counts separately. Include unstarted expected records in completeness, but not in attempted-request validity. All raw failures remain visible even if application safely abstains.

## 3. Measurement and budget boundary

- Separate startup/cold, prompt/prefill, decode, queue, request-wall and job-wall metrics; report p50/p95 nearest-rank with sample n and outcome counts, not a population guarantee. Actual phase timings only when instrumentation exposes them; otherwise UNAVAILABLE.
- Track accepted spans, raw finish reasons, token counts, provider errors, peak allocated/reserved VRAM where exposed, GPU memory before/after, CPU/RAM, disk, model/runtime hashes and actual settings. Never expose raw private content or credentials; only public synthetic text permitted for this feasibility design.
- Throughput = completed valid jobs / measured wall interval, with completed/failed/missing counts and concurrency. Measure cold/warm separately. Do not silently drop timeout or aborted observations. Report successful latency distribution and failure/timeout distributions separately.
- Immediate stop on OOM, security/no-egress violation, unexpected model/endpoint/config, unauthorized resource usage, budget overrun or unsafe output acceptance. Failures of ordinary schema validation are recorded and the combination stops at its screening gate; no silent repair/retry. Resource reservation and actual VRAM headroom/cost/hour cap remain OPEN until R0-08; no universal numeric SLO is assumed.
- Runtime schema/anyOf support and tokenizer/context fit must be checked before generation; no arbitrary cap inflation. Freeze exact output cap after tokenizer budget calculation, before comparing combinations. A longer deadline is not a quality improvement.
- For real R3 expert quality, independent Data Steward/SMEs must freeze group-disjoint calibration/holdout, labels and thresholds before evaluation. No public development fixture becomes blind holdout. Formal organizational SLO, expert thresholds, rubric publication and cost approval remain open.

## 4. Status

R0-05 technical draft prepared under D-022. Numerical engineering caps/targets above are proposals, **not approved spending, benchmark execution, or final acceptance values**. R0-05 remains PARTIAL / OPEN until executable campaign limits (R0-07/08), owner-approved resource envelope and independent quality plan are resolved. R0-06 offline installation/recovery preparation is independent and can proceed conditionally. Full R0 remains not PASS, server rental NO_GO; all original Stage11 tests PENDING_SERVER; Stage12 NOT_STARTED. No new runtime tests for this documentation-only amendment; previous R0-04-E CI evidence is separate.


### R0-07 candidate (2026-12-06)

Added a fixed public synthetic A/B feasibility runner and MockTransport tests, reusing actual provider/criterion service and independent final-record validation. Default dry run no network/GPU; live opt-in requires private operator manifest, clean pinned checkout, loopback credential, local GPU snapshots, one slot at a time with exclusive persistent journal, no automatic retries, per-criterion wall deadline, bounded 20 dispatches/slot, 80 across four unique slots within a single campaign directory. Model/runtime hashes are operator-attested, not independently verified. Failures/not-run recorded separately; no raw content or official score. Server-side cancellation, peak VRAM/phase timings, real runtime compatibility and global resource enforcement require actual operator/server evidence. Phase C/D excluded. CI pending, no live request authorized. See docs/ai/06_r0_07_bounded_campaign_runbook.md.


### 2026-12-06 — R0-07 PASS (offline bounded feasibility harness)

Final verified commit `7e4f1530fd5b4eeba13f67046a2e23de8df99cdf`, [CI 47651135501](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47651135501) SUCCESS: 25 focused bounded-campaign tests, 66 provider tests, 849 non-DB pytest PASS (11 skips, 1 warning), 54 benchmark and 12 Stage02 unittest PASS, pip check PASS. Earlier CI 47650950175 and 47651041711 also passed; identity mismatch global halt and durable claims/receipts were added after code review. All four A/B combinations executed only through MockTransport: exactly 20 dispatches each, 80 total across independent simulated slots, 18 B final criterion records including one no-request novelty abstention. Negative tests cover invalid manifest, timeout, transport/schema/identity failure, unstarted outcome accounting, no retry, concurrent/repeated slot refusal, immutable manifest, interrupted journal, fatal halt, symlink refusal and persistence failure before dispatch. Default CLI dry-run no network/GPU. No production service files changed. Actual live HTTP, artifact identity, GPU peak/cancellation, server phase timing, OOM/no-egress, quality and model choice PENDING_SERVER; snapshot metrics are not per-request attribution. Runner records criterion summaries, not full document reports or full-corpus C/D; those require separate approval and plan. Directory-local ledger is not distributed quota or approval system. R0-07 offline engineering gate PASS. R0-08 source review begins; no purchase, server/model/GPU execution or procurement authorized. R0-04-Q BLOCKED, R0-05 PARTIAL, full R0 not PASS, Stage11 BLOCKED, Stage12 NOT_STARTED, rental NO_GO.


### 2026-12-06 — R0-08 resource proposal

[Candidate resource envelope](07_r0_08_candidate_resource_envelope.md) records both original BF16 model candidate upstream revisions (Qwen2.5-7B-Instruct a09a35458c702b33eeacc393d103063234e8bc28, Qwen3-14B 40c069824f4251a91eefaf281ebe4c544efd3e18); public metadata only, no artifact acquisition. At 8192 tokens and one BF16 sequence, estimated weights+KV 14.63/28.82 GiB; 4 GiB unmeasured runtime allowance and 20% planning headroom; one exclusive 48 GB-class GPU quote target, 16 vCPU/64 GiB RAM/200 GiB free storage, 6h proposed first A/B reservation ceiling with stricter actual campaign expiry <=160 min. These are engineering assumptions, not measurements or approved resource/spending. Runtime security/compatibility/image digest, exact tokenizer budget, artifact hashes/import/legal, actual quote/host and owner authorization OPEN. No old vLLM version or quantized substitute silently approved. R0-08 PARTIAL, R0-09 independent review eligible under D-022; full R0 not PASS, rental NO_GO, Stage11 BLOCKED, Stage12 NOT_STARTED. No new runtime tests for docs-only proposal.


### D-023 — CONFIRMED: bounded technical feasibility exception (2026-12-06)

Owner explicitly approved the proposed separation of technical model feasibility from independent scientific acceptance, retaining two model candidates, both V1/V2 contracts, a maximum of 80 initial generation dispatches, and prior review of runtime, artifacts, compatibility and cost. This amends only the sequencing/rental rule in D-021/D-022: independent expert reference (R0-04-Q) and final expert quality thresholds no longer prevent a separately gated, synthetic-only A/B feasibility trial. Full R0 is NOT PASS, Stage11 BLOCKED, Stage12 NOT_STARTED. All 56 original real acceptance IDs and D-017/D-020 quality/security/destination requirements remain in force. No official grade, final model selection, product validation, or production acceptance from this trial.

This decision authorizes preparation, not spending, acquisition of paid resources, actual inference, production or secret changes. Before booking, complete the documentary and acquisition checks F0-01..06 and obtain explicit owner approval of the concrete host, all-inclusive cost ceiling/currency, reservation period and operator. After booking, F1/R1 actual isolation, image/artifact identity, driver, token budget, authenticated local endpoint and resource preflight must pass before any generation; only a separately authorized private campaign manifest may permit R0-07 execution. See `docs/deployment/13_d023_bounded_feasibility_preflight.md`. No automatic extension, retry, shared workload access or phase C/D. Proposed six-hour reservation, 48 GB-class GPU, 120s per criterion and <=160 min campaign expiry are planning ceilings, not a financial approval. Current status: D-023 CONFIRMED; FEASIBILITY_PREPARATION IN_PROGRESS; SERVER_RENTAL_NO_GO; LIVE_EXECUTION_NOT_AUTHORIZED.

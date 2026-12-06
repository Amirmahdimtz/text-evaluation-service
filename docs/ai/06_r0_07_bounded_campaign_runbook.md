# R0-07 — Bounded feasibility campaign runner

Status: offline engineering PASS, CI 47651135501; live execution NOT AUTHORIZED. No live execution authorized by D-022. Uses production LocalLlmProvider and CriterionEvaluationService, existing V1/V2 validators and independent Stage03 final-record validation; no model download/start, DB or external fallback. Phase A/B only, not a full-corpus run (C/D require separate planning).

Default, from repository root:

```bash
python -m scripts.benchmark.run_r0_07_feasibility
```

Reads only public fixture/rubric, prints fixed task plan and hashes. Four slots (1-v1, 1-v2, 2-v1, 2-v2); each A=3 model criteria then B=17 model criteria + deterministic novelty abstention. Maximum 20 generation dispatches per slot, 80 per campaign, one attempt/inflight. Stop slot on first failure, mark remaining criteria NOT_RUN; transport, timeout, model identity, unexpected exception and unsafe final output halt campaign. Schema/incomplete-output failures stop that slot, not a permission to retry; operator may run another already approved slot. Model metadata GET separately from generation dispatch count. Dispatch count is an upper bound on client calls, not proof of received upstream requests. End-to-end criterion wall timeout <=120s including admission and parsing; cancellation does not prove remote GPU stopped. Fixed campaign UTC expiry <=160 min from first eligible execution; no automatic scheduling.

## Future live operation — NOT AUTHORIZED NOW

D-023 approves the sequencing amendment; only after separate F0 resource approval and actual F1/R1 provenance and resource verification: on dedicated Linux host, create an owner-only (0700) absolute directory outside checkout. Place 0600 approval.json there with exactly the following fields (values below are descriptions, NOT approved settings):

- approval_id (safe identifier, actual approval record); expires_utc (UTC YYYY-MM-DDTHH:MM:SSZ; <=9600 seconds away); source_commit (40-char exact clean Git SHA); fixture_sha256 and rubrics_sha256 (from dry run).
- port (1024–65535 on 127.0.0.1 only); timeout_seconds (1–120); max_context_tokens (2048–32768); max_output_tokens (128–2048, below context); thinking_mode (runtime_default/disabled). Tokenizer budget and runtime compatibility must be verified before authorizing; same settings across both contracts.
- models (exactly two objects with api_id, revision, artifact_sha256, tokenizer_sha256, runtime_sha256; distinct served IDs and artifact digests). Operator must independently verify these identities, no label implies cryptographic verification.
- operator_attests_isolation_and_artifacts: true only after documented verification, including model-side credential enforcement, dedicated resources, network isolation and server-side abort monitoring. Manifest is an operator assertion, NOT an authorization system or independently verified signature.

Inject TES_R0_07_MODEL_TOKEN privately; no token in manifest, command args or Git. After explicit approval only, execute one slot with its matching loaded model:

```bash
python -m scripts.benchmark.run_r0_07_feasibility --execute-approved --campaign-dir "$APPROVED_CAMPAIGN_DIR" --slot 1-v1
```

Sequentially use the same directory and approved manifest; no changes, no automatic model switches or retries. Directory-level lock plus immutable manifest digest and exclusive slot journal prevent concurrent/repeated slot execution within this directory; interrupted journals block further execution. Do not copy/delete journals or create another directory to evade budget. A new campaign requires new approval. The runner is not a distributed resource quota; operator must enforce same campaign and GPU cancellation, stop on external OOM/security/resource violations. Pre/post nvidia-smi snapshots are aggregate, not peak memory or request attribution; missing snapshots halt campaign. No automated inference after a fatal failure. Server phase timings unavailable unless separately instrumented.

Journal JSONL contains only IDs, criterion status/score/counts, request/schema hashes, approved declared version metadata, safe response metadata, timings and failures; no raw prompt/response, quote, reasons, credentials. Final report includes attempted upper bound, valid/failed/not-run and sample latency distributions. No raw quality claim, gold accuracy, or official grade; no full document report or Phase C output. Private journal retention/operator custody required. Public source remains unchanged. R0-07 offline checks can pass without live model; actual GPU and runtime compatibility PENDING_SERVER.


### 2026-12-06 — R0-07 PASS (offline bounded feasibility harness)

Final verified commit `7e4f1530fd5b4eeba13f67046a2e23de8df99cdf`, [CI 47651135501](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47651135501) SUCCESS: 25 focused bounded-campaign tests, 66 provider tests, 849 non-DB pytest PASS (11 skips, 1 warning), 54 benchmark and 12 Stage02 unittest PASS, pip check PASS. Earlier CI 47650950175 and 47651041711 also passed; identity mismatch global halt and durable claims/receipts were added after code review. All four A/B combinations executed only through MockTransport: exactly 20 dispatches each, 80 total across independent simulated slots, 18 B final criterion records including one no-request novelty abstention. Negative tests cover invalid manifest, timeout, transport/schema/identity failure, unstarted outcome accounting, no retry, concurrent/repeated slot refusal, immutable manifest, interrupted journal, fatal halt, symlink refusal and persistence failure before dispatch. Default CLI dry-run no network/GPU. No production service files changed. Actual live HTTP, artifact identity, GPU peak/cancellation, server phase timing, OOM/no-egress, quality and model choice PENDING_SERVER; snapshot metrics are not per-request attribution. Runner records criterion summaries, not full document reports or full-corpus C/D; those require separate approval and plan. Directory-local ledger is not distributed quota or approval system. R0-07 offline engineering gate PASS. R0-08 source review begins; no purchase, server/model/GPU execution or procurement authorized. R0-04-Q BLOCKED, R0-05 PARTIAL, full R0 not PASS, Stage11 BLOCKED, Stage12 NOT_STARTED, rental NO_GO.


### D-023 — CONFIRMED: bounded technical feasibility exception (2026-12-06)

Owner explicitly approved the proposed separation of technical model feasibility from independent scientific acceptance, retaining two model candidates, both V1/V2 contracts, a maximum of 80 initial generation dispatches, and prior review of runtime, artifacts, compatibility and cost. This amends only the sequencing/rental rule in D-021/D-022: independent expert reference (R0-04-Q) and final expert quality thresholds no longer prevent a separately gated, synthetic-only A/B feasibility trial. Full R0 is NOT PASS, Stage11 BLOCKED, Stage12 NOT_STARTED. All 56 original real acceptance IDs and D-017/D-020 quality/security/destination requirements remain in force. No official grade, final model selection, product validation, or production acceptance from this trial.

This decision authorizes preparation, not spending, acquisition of paid resources, actual inference, production or secret changes. Before booking, complete the documentary and acquisition checks F0-01..06 and obtain explicit owner approval of the concrete host, all-inclusive cost ceiling/currency, reservation period and operator. After booking, F1/R1 actual isolation, image/artifact identity, driver, token budget, authenticated local endpoint and resource preflight must pass before any generation; only a separately authorized private campaign manifest may permit R0-07 execution. See `docs/deployment/13_d023_bounded_feasibility_preflight.md`. No automatic extension, retry, shared workload access or phase C/D. Proposed six-hour reservation, 48 GB-class GPU, 120s per criterion and <=160 min campaign expiry are planning ceilings, not a financial approval. Current status: D-023 CONFIRMED; FEASIBILITY_PREPARATION IN_PROGRESS; SERVER_RENTAL_NO_GO; LIVE_EXECUTION_NOT_AUTHORIZED.

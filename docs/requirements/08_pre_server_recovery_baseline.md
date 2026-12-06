# Stage 11 — Approved pre-server recovery baseline (D-021)

**Effective:** 2026-12-06. **Source reviewed:** `4c16e851b1e9c34b0ad58ab64e2d32420b97e21d`. User approved starting the recovery plan after review of Simorgh's failures; this authorizes documentation and subsequent scoped offline preparation, not server purchase, GPU use, protected operations or Stage 12. **R0: IN_PROGRESS; server rental: NO_GO; Stage 11: BLOCKED; Stage 12: NOT_STARTED.** This is the controlling Stage 11 recovery amendment to the project Implementation Plan, D-017 and D-018/D-020, not a rewrite of Stages 01–10 or the architecture guide. Earlier records remain historical. The repository is public; no private data, credentials, topology or restricted artifacts are to be committed.

## 1. Decisions and boundaries

- D-018 (confirmed): production-grade, minimal proven complexity, four layers, Constructor DI, @inject, thin controllers, PostgreSQL and durable worker. No external inference, no weakened validation/security.
- D-020 (confirmed 2026-11-02): product implementation, safe repeatable temporary-server validation and install/handover package belong to the development team; recipient-specific enterprise identity, network enforcement, key custody, operating policy and final production certification belong to the recipient. The earlier reused D-020 label for conditional shared model reuse is historical; cite it as D-019 shared-reuse option (proposed), not a second confirmed D-020.
- D-021 (confirmed recovery direction, 2026-12-06): run R0 offline before renting another server, then R1–R5 in sequence on an authorized isolated environment; distinguish PRODUCT_VALIDATED from ORGANIZATION_PRODUCTION_ACCEPTED. Product handover may be reported independently once R1–R5 product assertions pass. The original Stage 11 acceptance ledger remains intact and full original Stage 11/Stage 12 production acceptance is not waived; destination-specific outstanding assertions are PENDING_ORGANIZATION in the separate matrix, never PASS. Stage 12 requires full Stage 11 gate and separate deployment permission.
- D-019 options remain proposed; specific deployment topology, hardware, candidate model revisions/runtime, thresholds, expert corpus and rental cap remain OPEN. Existing mandatory two-model comparison remains; no waiver inferred. No business-approved rubric or official grade before formal acceptance under D-015. R0 must resolve technical trial values before the live run, not invent recipient policy.
- Authorization: synthetic data only on rented test infrastructure unless separately approved; use a single recorded owner-approved bounded test campaign rather than ad hoc per-request approval on dedicated resources. No operations outside that campaign, no changes to other workloads, no public inference endpoint, no real confidential data or uncontrolled egress. A breach, OOM or exceeded approved budget stops execution. Access/privilege and operational authorization remain prerequisites.

## 2. Evidence and engineering conclusions

Historical operator reports (not new tests): prior shared model Qwen3-8B-AWQ/vLLM 0.10.2, RTX 3090 24 GiB shared; 45s deadline failures, 256-token truncated JSON; structured/unconstrained A/B 29.118s/2.327s both invalid; quote-only single criterion valid speech 18.37s and media 31.70s; research 35.887s failed MODEL_RULE_ABSTENTION_HAS_SCORE_OR_EVIDENCE. Last research prompt experiment was offline-only. Shared decode metrics suggest decoding dominates but do not prove an isolated root cause. See verification/03, 05 and 06. No new model selection, accuracy or performance claim.

The reviewed PsqlDbContext uses get_test_database_url() to construct its engine (development/loopback/test DB only); worker policy and main reject non-development; production YAML defaults LLM/Worker/HTTP security false. ProtectedEvaluationExecutor exists and synthetic isolated DB E2E is documented. Implement an explicit authorized staging composition, not removal of guards or blanket activation. Inspect config, migrations, auth, crypto, provider and deployment artifacts before modifying code.

AI wire contract: proposed quote-only exact unique source matching and deterministic Unicode codepoint half-open offsets in Python; absent/ambiguous quote rejected. Preserve full final CriterionInference, rubric anchors and report fields. Assessed must carry valid score/evidence; not_assessed must carry null score and empty evidence, both with valid reason. Reject contradictory/extra/duplicate/malformed/truncated output; never silently repair or delete fields. Model supplies semantic judgments; Python computes weights/coverage/overall score and verifies evidence. Candidate wire schemas and decoding modes must be tested with the same final strict validator, including long texts; quote-only is experimental until promoted by reviewed tests and real evidence.

## 3. R0 — offline no-rental gate

| ID | Deliverable and exit evidence | State |
|---|---|---|
| R0-01 | Approved scope, decision references, blocker/owner classification and complete 56-ID mapping; reconcile source plan and repo records | PASS (repository reconciliation verified at 47f727f; v1.2.0 source amendment reviewed in active conversation; user authorized sequential gate closure; manual Project Sources replacement remains unverified) |
| R0-02 | Explicit safe staging DB, migration, worker and service composition; configuration/secret validation, negative tests and real isolated PostgreSQL + Stub E2E | PASS (CI 47646318919, 47646318930 at 185c4d44) |
| R0-03 | Versioned AI wire candidates, parser/strict schema/quote/abstention, long text and regression fixtures across 18 criteria; no weakening of report | PASS (offline CI c4127c48; real runtime PENDING_SERVER) |
| R0-04 | Versioned permissible Persian development/calibration/holdout corpus, 18-criterion coverage, edge cases, group-disjoint splits, expert labels separate from fixtures | BLOCKED (R0-04-E PASS CI 47648499924; R0-04-Q independent expert labels/holdout unavailable; conditional offline continuation authorized D-022) |
| R0-05 | Freeze technical trial acceptance thresholds with owner (valid raw output, quality/MAE, evidence relevance, unsupported claims, abstention, job p95, failure rate, throughput, VRAM, repeatability, budget) before holdout | PARTIAL (bounded technical proposal; executable limits, resource envelope and expert-quality decisions OPEN) |
| R0-06 | Reproducible installation from clean CPU-only environment: pinned artifacts/dependencies, DB migration, auth, key references, health, backup/restore, Stub E2E | PASS (pinned clean CPU install + real synthetic restore CI 47650322304) |
| R0-07 | Bounded reproducible runner, dry run without network/GPU, run manifest and safe per-request phase/failure evidence, stop on budget/failure, no auto retry | PASS (offline runner/dry-run/MockTransport CI 47651135501) |
| R0-08 | Two candidate artifact/runtime plans; GPU VRAM incl. weight/KV/overhead, CPU/RAM/storage, isolation, allowed artifact import, authorized hours and cost ceiling | PARTIAL (public source pins + resource/quote proposal; approved runtime/artifacts/host/budget OPEN) |
| R0-09 | Pinned release candidate, real eligible CI suite and isolated DB/migrations, reviewed diff, secret/data leak review, no skipped mandatory offline check | IN_PROGRESS (single-commit CI and source review pending) |

R0 PASS requires all nine items evidenced. It is not GPU/AI quality acceptance. No server acquisition before R0 PASS. Prior offline CI and synthetic results are historical and do not close these new gates. Work in order R0-01 → R0-02 → R0-03 → R0-04/05 → R0-06/07/08 → R0-09; obtain explicit decisions where ownership, quality or spending is required. No runtime code modification in this documentation commit.

## 4. Authorized test-server gates

| Gate | Exit evidence |
|---|---|
| R1 Provision | clean installation pinned manifest; GPU/driver/storage, artifact hashes/license and actual runtime/tokenizer verification; private services, authorized test identity and real no-egress baseline |
| R2 Feasibility | two candidates sequentially; full strict output across 18 criteria and both status branches where applicable; fixed prompt/tokenizer/schema/settings and case IDs; record full generation, per-request phase timing, failures and resources. Reject candidates not meeting frozen technical thresholds |
| R3 Quality | locked, group-disjoint expert-labeled holdout in speech/media/research, compare both candidates on identical protocol; MAE/agreement, relevance/exact match, unsupported claims, abstention/coverage, injection, long input, repeatability; choose or REASSESSMENT_REQUIRED |
| R4 Protected E2E | authenticated API → encrypted DB → fenced worker → real internal model → validated/encrypted report, all three domains; tenant and auth negatives, idempotency, privacy, real test-environment no-egress and logs |
| R5 Performance/recovery | job/criterion latency p50/p95, throughput, peak VRAM, queue and failure rates under approved load, crash/restart/restore and rollback; complete install/handover bundle and independent review |

A gate may not be marked PASS from HTTP 200, partial JSON, Mock results, or a single successful criterion. Freeze acceptance values before trials; record failed attempts, denominators, actual configuration and limitations. Use same workload, comparable full valid outputs, one hypothesis at a time; don't inflate output cap or deadline without tokenizer/measurement evidence. Run no GPU work now. Required accepted backend output validity: 100% strict validation; raw generation success rate and semantic quality thresholds remain OPEN. No official score from candidate rubrics.

## 5. Original ledger and ownership

The original 56 IDs and oracles remain in the [traceability ledger](../verification/01_test_strategy_and_traceability.md); the [updated responsibility matrix](../verification/14_stage11_product_handoff_scope_matrix.md) maps each to one primary R1–R5 gate, 40 primary PRODUCT_TEST and 16 primary ORGANIZATION_HANDOVER. These primary roles are routing, not waiver: for each mixed oracle, test application assertion in product environment and retain recipient-specific assertion for destination acceptance, with separate evidence. An original ID stays PENDING_SERVER until its complete original oracle is satisfied. Product-specific and recipient-specific results must be independently recorded per assertion; no automatic closure. A named owner and permission are still required before real operations.

## 6. Current blockers (no historical evidence overwritten)

| Blocker | Offline action | Server action | Recipient-specific action |
|---|---|---|---|
| B11-01 | R0-08 campaign/permission template | R1 actual isolation, bounded permission | destination authorization |
| B11-02 | R0-08 model/runtime candidate manifest | R1/R2 verified artifacts, license/runtime | recipient import policy |
| B11-03 | R0-03/04/05 contract, corpus, thresholds | R2/R3 actual quality comparison | business/SME acceptance |
| B11-04 | R0-02/06 signed identity, role, transport config tests | R4 real test identity/TLS negatives | IdP/PKI/revocation |
| B11-05 | R0-02/06 key lifecycle, encryption, restore checks | R4/R5 safe encrypted deployment/restore | retention/key custody/rotation |
| B11-06 | R0-02 staging deployability (protected executor already exists) | R4 real protected end-to-end | destination deployment |
| B11-07 | R0-02/06/09 config/logging and supply chain checks | R1/R4 actual test environment No-Egress/logging | corporate firewall/monitoring |
| B11-08 | R0-05/07/08 workload and budget | R5 measured load/restore | production SLO/RPO/RTO |
| B11-09 | R0-03/04/05 candidate rubric/review rules | R3/R4 quality and scoped review | formal business policy |
| B11-10 | R0-06 runbook/metrics/backup | R5 restore/incident rehearsal | operational ownership |

All ten blockers remain open until the relevant evidence is obtained. Full production acceptance remains pending; product-specific completion must not be delayed by unrelated enterprise procurement, nor claim corporate controls have passed.

## 7. Progress

Documentation reconciliation only; no code, GPU, DB migration, production operations, secret changes, rental or new runtime tests performed. R0-01 closure evidence requires verified Git diff, matrix integrity and synchronization of the user-held source plan; other eight R0 items are open or not run. Next task after R0-01 is R0-02 targeted staging deployability review and implementation, not GPU operation.

## 2026-12-06 — R0-01 closure / R0-02 candidate

User confirmed sequential offline gate progression and reported successful fast-forward to 47f727f on main. The active v1.2.0 amendment was reviewed and agrees with D-021, the 56-ID matrix and unchanged architecture. Manual replacement of the older Project Sources attachment has not been independently observed; use v1.2.0 as the effective plan. R0-01 document reconciliation PASS, no server or product acceptance implied.

R0-02 adds an explicitly isolated synthetic Linux staging profile using owner-only private settings, a distinct loopback PostgreSQL URL secret, explicit staging migration switch, signed identity and AES-GCM, single inference/worker in flight and one attempt, same-host authenticated loopback inference, no production activation. A separate CI PostgreSQL job tests the staging composition with an HTTP stub only. No raw confidential data is permitted in this profile. CI and all real acceptance evidence remain pending until observed; no R0-03 entry until R0-02 gate passes. Actual deployment, network enforcement, artifact hashes and model quality remain PENDING_SERVER.

### R0-02 initial CI observations

Candidate 2e4a8134: Stage07/08 and Stage11 preflight workflows succeeded. Stage10 workflow validation initially failed (plain YAML scalar contained colon-space in --only-binary=:all:); corrected at 70a9fcb. Stage10 run 47646166132 staging job reported successful config and actual staging migration/Stub E2E steps, but full regression not yet accepted. Stage05/06/09 full regression runs failed: Stage05 log reports 35 vLLM diagnostic tests rejected by STAGE11_PROBE_ENVIRONMENT_REFUSED because synthetic MockTransport tests inherited the CI PostgreSQL URL. Preserve runtime safety guard, isolate test environment and explicitly refuse new staging settings/DSN in standalone live probe and legacy development Docker runner. Re-run all affected CI before R0-02 PASS. No live model or GPU access.


### 2026-12-06 — R0-02 PASS (synthetic isolated staging)

Final verified commit 185c4d44ffd800f49c49a023110a0f62ec4986cd. [CI 47646318919](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47646318919) and [CI 47646318930](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47646318930) completed success. Actual isolated PostgreSQL 17 migration/drift check, signed API/Worker subprocess E2E using loopback Stub in both development and staging, Compose isolated development runner, scoped DB/rubric/worker regressions passed. Staging job: 144 focused pytest + 1 explicit real process E2E PASS. Development job: 757 full pytest PASS, 1 opt-in process E2E skip covered by dedicated successful test steps, 1 warning; Stage03 unittest 41, Stage02 unittest 12; OSV found no known vulnerabilities in scanned Python scope. Stage05/06/09 earlier run failures and first Stage10 YAML failure retained above; test environment isolation correction verified by full suite. No confidential data, GPU/real LLM, server rental, Production or organizational certification. R0-01 and R0-02 PASS; user-authorized sequential R0-03 starts; all 56 original real gates remain PENDING_SERVER, R0-04–09 not started, Stage11 BLOCKED, Stage12 NOT_STARTED, rental NO_GO.

### R0-03 candidate implementation (offline contract)

Versioned v1 original offsets remains default; candidate v2 `openai-chat-quote-only-v2` is explicitly selectable in development/isolated synthetic staging only. v2 evidence is an array of exact quote strings (source_kind/offsets generated by Python), explicit score required, mutually exclusive assessed/not_assessed schema branches plus independent typed validation, strict duplicate-key/size/finish-reason checks, absent/ambiguous/overlapping matches rejected; no fuzzy normalization or silent correction. Historical diagnostic source-anchor logic reused. Corrected final v1 and Core bounds check because Python slicing clamps an out-of-range end. Distinct persisted prompt version stage08-prompt-candidate-0.4-quote-only-v2. Candidate choice, real runtime support of anyOf, decoding overhead and semantic quality remain PENDING_SERVER; no default changed. New tests cover all 18 raw wire criterion codes, both branches, invalid responses, real provider MockTransport+engine three domains, long-document synthesis and explicit real isolated staging PostgreSQL+stub for v2. Research novelty remains application-level abstention without trusted source. R0-03 remains IN_PROGRESS until CI proof.


### 2026-12-06 — R0-03 PASS (offline, not AI quality)

Verified commit `c4127c48fc96b48b027963b91509df521867afe7`: all eight triggered workflows succeeded. [Stage10 CI 47647194782](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47647194782): 830 pytest PASS, 1 opt-in process skip covered by dedicated E2E, 1 warning; staging 144 focused pytest and separate V1/V2 PostgreSQL/API/Worker process E2E each PASS. Stage03/02 unittest 41/12 PASS, OSV no known vulnerabilities in scanned Python scope. [Stage07 CI 47647194935](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47647194935): 66 focused and 813 broad non-DB PASS (11 skips). [Preflight CI 47647194753](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47647194753): 59 safety + 322 focused offline PASS, candidate image PASS. Initial `52edd891` CI failed on historical V1 schema fingerprint because the added model docstring became JSON Schema description; `c4127c48` preserved the exact prior fingerprint, without changing tests or weakening validation. V2 remains opt-in, not selected; real runtime compatibility, speed and semantic quality PENDING_SERVER. R0-03 closed; R0-04 begins with synthetic development fixtures and independent expert-label/holdout preparation. No GPU, confidential data, rental or Production permission. Stage11 BLOCKED, Stage12 NOT_STARTED, rental NO_GO; all 56 original real gates remain PENDING_SERVER.


### R0-04 — public synthetic development corpus v1 (2026-12-06)

Created 13 fictional Persian cases (speech 5, media 4, research 4), with 18 target criteria, short/medium/long design buckets, long repetitive stress cases, ZWNJ/mixed script, repeated quotes, a same-group viewpoint pair, unsupported numbers, mismatched fictional citations, untrusted prompt injection, incomplete text and absence of comparative corpus. These are engineering fixtures, NOT independently rated gold data; quality_bucket describes design intent, not measured quality or a label. All are public DEVELOPMENT only (no calibration or holdout claim). The manifest generator binds exact UTF-8 SHA-256 per case and uses the existing Stage03 validator schema. No confidential data or expert scores are included.

```bash
python scripts/benchmark/build_r0_04_synthetic_manifest.py
python -m unittest discover -s scripts/benchmark -p "test_*.py" -v
```

**Remaining gate:** independent authorized Data Steward must supply permissible Persian corpus and record provenance/permission, group near-duplicates and related authors/sources before splitting, use independent calibration and private blind holdout. Store texts, hashes, labels and split manifest only in approved storage. At least two qualified independent raters per domain are proposed for technical reference labels; record each criterion's applicability, status, score 0–5 or null, reason and exact source evidence offsets; adjudicate disagreements without model outputs; freeze separate expert label revision and holdout manifest. No numeric sample size or thresholds are inferred: OD-14 owner decision remains open. Research novelty without authorized comparative corpus must abstain. A public fixture cannot be a blind holdout, and generated scores must never be treated as expert labels. R0-04 remains IN_PROGRESS/BLOCKED_ON_PERMISSIBLE_CORPUS_AND_EXPERT_LABELS; R0-05 not started; MAE/agreement/relevance NOT_MEASURABLE, actual model quality PENDING_SERVER. Rental NO_GO.


### R0-04 synthetic fixture verification (2026-12-06)

[CI 47647628973](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47647628973) on `bc2314c5141d94ae660538d0190422fd03f18480` completed SUCCESS: 66 provider tests, 813 broad non-DB pytest (11 skipped, 1 warning), 46 Stage03 benchmark unittest including five new synthetic corpus tests, 12 Stage02 unittest. Public development fixture/manifest compatibility and coverage PASS; R0-04 gate itself BLOCKED pending independently authorized corpus, expert labels, adjudication and private group-disjoint calibration/holdout. No expert score, production data or live model test was generated. R0-05–09 not started; Stage11 BLOCKED, Stage12 NOT_STARTED, rental NO_GO.



### D-022 — Offline continuation without organizational reference data (2026-12-06)

User explicitly stated no organizational sample corpus or expert raters are available and asked the assistant to continue independently. Confirmed authorization: proceed with **offline engineering preparation**, including parallel/conditional R0-05–09 work without pretending R0-04 expert acceptance has passed. Split R0-04 evidence into R0-04-E (engineering reference preparation) and R0-04-Q (independent expert reference/locked holdout). This is a sequencing decision, not a waiver of original quality or rental gates. R0-04-Q remains BLOCKED; original R0-04 and full R0 remain not PASS. Stage11 BLOCKED, Stage12 NOT_STARTED, rental NO_GO until full gate or an explicitly approved separate bounded feasibility campaign amendment; no purchase, GPU use or production authorized here.

R0-04-E adds `scripts/benchmark/fixtures/r0_04_engineering_expectations_v1.json`: 21 AI-authored engineering expectations spanning all 18 candidate criterion codes, including 4 required novelty abstentions (existing deterministic rule) and 17 provisional range/abstention expectations. Anchors are exact illustrative source snippets, not exclusive valid evidence, expert labels or gold standard. Public development fixture only, no blind holdout. The separate offline evaluator `scripts/benchmark/evaluate_r0_04_engineering.py` checks one complete run of final Stage03 records (13 documents x 6 = 78 expected), exact public text/case/domain, unique case/criterion, common run/model identity, existing validator including novelty/offset rules, missing/invalid outputs and redacted aggregates. A mismatch to an authored semantic expectation is a diagnostic, NOT automatic failure of structural integrity or a verified quality score. No raw generation validity, MAE, human agreement, semantic relevance, external truth or fairness inferred. Raw request outcomes including timeouts and retries must still be captured in R0-07.

```bash
python scripts/benchmark/evaluate_r0_04_engineering.py --input /approved/local/public-fixture-results.jsonl
python -m unittest discover -s scripts/benchmark -p "test_*.py" -v
```

These counts are design counts only; no real inference results. R0-04-E implementation candidate, CI pending. R0-05 technical planning may start after R0-04-E validation; independent quality thresholds and budget remain OPEN. Proposed technical acceptance floor (not an achieved result): 100% strict validation of accepted backend results; all expected case/criterion outcomes accounted for; zero accepted fabricated offsets, duplicate results, invalid novelty scores, cross-tenant access, uncontrolled egress or unsafe publication. Raw generation success, semantic agreement and latency/resource targets must use explicit independent denominators and measured workload; no arbitrarily claimed accuracy, no automatic fallback or retries. R0-05 technical threshold/budget work is not complete.


### 2026-12-06 — R0-04-E verified; R0-05 technical proposal

[CI 47648499924](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47648499924) at `3ea844c85fe046441fec44582efd78cabf75cb50` completed SUCCESS: 66 provider tests, 813 broad non-DB pytest (11 skipped, 1 warning), 54 benchmark unittest (8 new reference-check tests), 12 Stage02 unittest, pip check PASS. R0-04-E PASS (offline public reference and evaluator); R0-04-Q BLOCKED (independent experts and private calibration/holdout unavailable). Full original R0-04 not PASS. D-022 allows independent offline engineering continuation, not a waiver of quality or rental gates.

[R0-05 bounded engineering proposal](../ai/05_engineering_benchmark_gates.md) now records explicit small-sample screening rules, 12 + up to 68 request plan for two models/two contracts, proposed 120s/request wall ceiling and maximum 160 minutes aggregate request allocation, with explicit denominator and stop rules. These are engineering proposals, not measured SLOs, approved rental hours or expert thresholds. R0-05 PARTIAL; actual runnable campaign/owner-approved resource cap and expert-quality plan remain OPEN. R0-06 independent offline preparation is next; no server or GPU operation authorized. Stage11 BLOCKED, Stage12 NOT_STARTED, rental NO_GO.

### R0-06 implementation candidate (2026-12-06)

Added [clean CPU installation/recovery runbook](../deployment/12_r0_06_clean_install_and_restore.md), a wheelhouse hash-lock builder and a new explicit --execute-isolated --staging-restore mode on the existing runner. The dedicated synthetic test will quiesce API/Worker, dump only the unique Compose DB, restore into a new unique DB, validate schema and encrypted report read with correct/wrong ephemeral AES keys and cross-tenant denial. No destructive cleanup or real secrets; volume retained, cleanup failure fails the run. Clean CI job resolves public wheels, installs all exact captured bytes offline with require-hashes/no-deps, pip check, actual Docker/PG/Stub recovery drill. Artifact acquisition trust, fixed approved destination image and real RPO/RTO remain pending. R0-06 IN_PROGRESS until CI. No GPU or server rental authorized.

### R0-06 first clean drill verified; freeze replay candidate

CI 47649881461 job 146083238547 completed SUCCESS: fresh hash-checked wheelhouse installation, pip check, 21 focused tests, actual staging migration/API/Worker/Stub V2, dump/restore into a fresh DB, authorized report equality, wrong-key/cross-tenant denial, no new inference, container stopped with volume retained. Captured 36 exact wheel hashes for Linux x86_64 Python 3.12.16 and PostgreSQL observed digest sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9; next clean CI must reproduce from these pinned artifacts, not re-resolve dependencies. No actual model, GPU, destination restore or production data. R0-06 remains IN_PROGRESS until pinned replay and regressions verified.


### 2026-12-06 — R0-06 PASS (clean CPU synthetic install and restore)

Final verified commit `58cc8cd464b6e0a2bb353bbf7b67bdaff6de1872`, [CI 47650322304](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47650322304), all three jobs SUCCESS. Clean install of 36 exact Linux x86_64/Python 3.12.16 wheel hashes, pip check PASS, 25 focused safety tests PASS; actual dedicated PostgreSQL staging migration, real supervised API/Worker, authenticated V2 stub, backup and restore into new DB, schema check, encrypted report equality, wrong-key and tenant negatives, no GPU requests, container stopped/volume retained. PostgreSQL pinned manifest digest sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9, observed image ID sha256:27aa017e1766f3ab3af3701c15f045b222603c679d06876caadc9d24f6093ade. Existing staging and development process E2E and full regression 841 PASS, 1 opt-in skip covered by dedicated test, 1 warning; Stage03 54 and Stage02 12 unittest PASS, OSV no known vulnerabilities in scanned Python scope. First clean run 47649881461 PASS; replay 47650098148 failed at lock file comparison due to JS ordering of package names sharing prefixes (wheel hashes unchanged), corrected at fb6eed1 and replay 47650187929 PASS; final local Linux Docker guard tested in 47650322304. No model/GPU, confidential data, production or destination operations. Temporary synthetic archive is not a production encrypted backup; real platform provenance/legal/OS scans, model artifact, operational no-egress, key custody and RPO/RTO remain PENDING_SERVER/ORGANIZATION. R0-06 engineering gate PASS, R0-07 source review started; executable bounded campaign not yet implemented. Full R0 not PASS (R0-04-Q BLOCKED, R0-05 PARTIAL), Stage11 BLOCKED, Stage12 NOT_STARTED, rental NO_GO.


### R0-07 candidate (2026-12-06)

Added a fixed public synthetic A/B feasibility runner and MockTransport tests, reusing actual provider/criterion service and independent final-record validation. Default dry run no network/GPU; live opt-in requires private operator manifest, clean pinned checkout, loopback credential, local GPU snapshots, one slot at a time with exclusive persistent journal, no automatic retries, per-criterion wall deadline, bounded 20 dispatches/slot, 80 across four unique slots within a single campaign directory. Model/runtime hashes are operator-attested, not independently verified. Failures/not-run recorded separately; no raw content or official score. Server-side cancellation, peak VRAM/phase timings, real runtime compatibility and global resource enforcement require actual operator/server evidence. Phase C/D excluded. CI pending, no live request authorized. See docs/ai/06_r0_07_bounded_campaign_runbook.md.


### 2026-12-06 — R0-07 PASS (offline bounded feasibility harness)

Final verified commit `7e4f1530fd5b4eeba13f67046a2e23de8df99cdf`, [CI 47651135501](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47651135501) SUCCESS: 25 focused bounded-campaign tests, 66 provider tests, 849 non-DB pytest PASS (11 skips, 1 warning), 54 benchmark and 12 Stage02 unittest PASS, pip check PASS. Earlier CI 47650950175 and 47651041711 also passed; identity mismatch global halt and durable claims/receipts were added after code review. All four A/B combinations executed only through MockTransport: exactly 20 dispatches each, 80 total across independent simulated slots, 18 B final criterion records including one no-request novelty abstention. Negative tests cover invalid manifest, timeout, transport/schema/identity failure, unstarted outcome accounting, no retry, concurrent/repeated slot refusal, immutable manifest, interrupted journal, fatal halt, symlink refusal and persistence failure before dispatch. Default CLI dry-run no network/GPU. No production service files changed. Actual live HTTP, artifact identity, GPU peak/cancellation, server phase timing, OOM/no-egress, quality and model choice PENDING_SERVER; snapshot metrics are not per-request attribution. Runner records criterion summaries, not full document reports or full-corpus C/D; those require separate approval and plan. Directory-local ledger is not distributed quota or approval system. R0-07 offline engineering gate PASS. R0-08 source review begins; no purchase, server/model/GPU execution or procurement authorized. R0-04-Q BLOCKED, R0-05 PARTIAL, full R0 not PASS, Stage11 BLOCKED, Stage12 NOT_STARTED, rental NO_GO.


### 2026-12-06 — R0-08 resource proposal

[Candidate resource envelope](../ai/07_r0_08_candidate_resource_envelope.md) records both original BF16 model candidate upstream revisions (Qwen2.5-7B-Instruct a09a35458c702b33eeacc393d103063234e8bc28, Qwen3-14B 40c069824f4251a91eefaf281ebe4c544efd3e18); public metadata only, no artifact acquisition. At 8192 tokens and one BF16 sequence, estimated weights+KV 14.63/28.82 GiB; 4 GiB unmeasured runtime allowance and 20% planning headroom; one exclusive 48 GB-class GPU quote target, 16 vCPU/64 GiB RAM/200 GiB free storage, 6h proposed first A/B reservation ceiling with stricter actual campaign expiry <=160 min. These are engineering assumptions, not measurements or approved resource/spending. Runtime security/compatibility/image digest, exact tokenizer budget, artifact hashes/import/legal, actual quote/host and owner authorization OPEN. No old vLLM version or quantized substitute silently approved. R0-08 PARTIAL, R0-09 independent review eligible under D-022; full R0 not PASS, rental NO_GO, Stage11 BLOCKED, Stage12 NOT_STARTED. No new runtime tests for docs-only proposal.


### R0-09 candidate review (2026-12-06)

[Release candidate verification](../verification/21_r0_09_release_candidate.md) triggers all nine workflows on one commit, adds bounded Git-object hygiene/traceability check and corrects protected Worker defense-in-depth for contradictory abstention/novelty, with focused tests. README reconciled to actual synthetic staging and CPU restore. CI pending. No new server or production authorization; R0-04-Q BLOCKED, R0-05/08 PARTIAL, rental NO_GO.

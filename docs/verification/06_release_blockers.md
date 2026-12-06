# Stage 11 — Release Blocker and Preflight Decision Register

> **2026-12-06 recovery amendment (D-021):** [Current pre-server recovery baseline](../requirements/08_pre_server_recovery_baseline.md) controls current Stage 11 sequencing and product/recipient boundaries. R0 IN_PROGRESS, rental NO_GO, Stage11 BLOCKED, Stage12 NOT_STARTED. Historical evidence below is preserved; no test is passed by this amendment. The current OFFLINE / SERVER / ORGANIZATION action matrix is in section 6 of the recovery baseline. The ten historical blocker IDs and execution evidence remain intact. All open until relevant evidence; no blanket approvals.


**Date:** 2026-10-28 · **Overall stage status:** `BLOCKED` · **Next stage:** unauthorized until Stage 11 PASS and separate Production approval. All organizational owners below are **roles from existing documents**, not confirmed signatories.

| ID | Priority | Open prerequisite / blocker | Required accountable owner | Closure evidence |
|---|---|---|---|---|
| B11-01 | P0 | Signed Stage11 authorization, isolated staging, test identities, data classification, allowed network actions and explicit resource/stop window not provided | Security + Infra/SRE + Data Steward/Legal | Approved test plan, named approvers and sanitized approval reference stored securely |
| B11-02 | P0 | Real model and vLLM pinned artifact revisions, import/legal license, tokenizer checksum and full software supply-chain attestations absent | MLOps + AI Lead + Security + Legal | Immutable private hashes, license and exact image/SBOM/vulnerability acceptance (`S04-S11-06`, `S07-S11-06`) |
| B11-03 | P0 | Golden three-domain corpus, qualified expert labels, holdout protocol and numeric AI thresholds `OD-14` not approved | Data Steward + SMEs + AI Lead + Product Owner | Adjudicated split manifests and signed metric acceptance thresholds |
| B11-04 | P0 | Organizational SSO/JWKS refresh/revocation, roles/reviewer assignment and ingress TLS/mTLS policy absent | IAM + AppSec + PKI + Product Owner | Authorized identity infrastructure, token revocation tests, full-path gateway protection, successful negative access cases |
| B11-05 | P0 | KMS/envelope keys, retention/legal hold, backup and secure source access policy `OD-08` unapproved | Security + Data Steward + KMS/DBA | Signed policy, scoped key lifecycle, isolation/restore, no leaked source or key |
| B11-06 | P0 | API/DB guards currently development-only; secure enterprise Worker source resolver/executor intentionally not wired | Software Architect + Security + DBA + AI Lead | Reviewed approved staged adapter/integration patch; safe end-to-end tests using real authorized model, without bypassing security controls |
| B11-07 | P0 | No corporate No-Egress, segmentation, multi-sink log-redaction or supply-chain proof | Network Security + SecOps + SRE | Authorized packet and DNS/TCP evidence, trace/log review, provenance/license signoff |
| B11-08 | P0 | Actual workload, SLO/RPO/RTO, GPU/VRAM and approved load/failure-injection budgets `OD-12/13` missing | SRE + Infrastructure + Product Owner | Approved threshold and abort policy, measured load/soak and restore run artifacts |
| B11-09 | P1 | Rubric/scoring/reviewer governance `OD-03/04/06/09/11` remains `OPEN`; Stage12 business signoff not granted | SMEs + Product Owner + Reviewer Lead + AI Quality | Approved policy for applicable Stage11 acceptance and separate Stage12 official release |
| B11-10 | P1 | Organization-owned incident monitoring, audit retention, on-call/restore/change management not assigned | SRE + Security + Operations | Approved operational runbooks, alerts and ownership with controlled staging rehearsal |

**Approval conditions:** A user's request to start Stage11 authorizes planning, not unbounded privileged execution, moving proprietary artifacts, exposing confidential data, altering shared containers/network/secrets, applying migrations to organizational DB, downloading models or starting GPU load. Do not request credentials in chat or store them in GitHub.

**First permitted next action:** receive approved **nonsecret** staging readiness metadata and role/approval references. The [host-only inventory](07_stage11_readonly_preflight.md) was actually run by the operator on Simorgh (13 offline safety tests passed; one RTX3090 observed); that snapshot did **not** validate inference capacity. The new bounded [read-only container/package-and-loopback metadata probe](08_stage11_container_metadata.md) is tested only off-host and can be used by an appropriately authorized local operator with scoped Docker metadata/exec and optional loopback model-list permission. Do **not** use it without authorization or treat this as a full security/runtime acceptance test. If mandatory approvals remain absent, retain `BLOCKED`. All 56 enterprise tests remain `PENDING_SERVER`.

## Decision/Progress policy

- Record Stage11 `BLOCKED` after starting documentation-only preflight, not `DONE`.
- Record no numeric quality, throughput or No-Egress status as passed.
- Preserve existing 240 CI and 226 operator-reported Simorgh offline passes as historical *local* evidence, not Stage11 results.
- Stage12 is not authorized and cannot start without the independent Stage11 acceptance gate.
 
## Bounded synthetic smoke authorization and remaining boundary — 2026-10-28

The user authorized exactly one minimal synthetic-only inference against the existing internal service. A [one-shot bounded probe](09_stage11_single_inference_smoke.md) with 35 assistant-host synthetic tests has been prepared; **no real inference has yet been observed or executed by the assistant**. This narrowly authorizes requesting the single synthetic inference at the approved loopback endpoint; it does not resolve B11-01 (enterprise staging/security/data approval), B11-02/03 (artifact and gold dataset), B11-06 (protected Worker), B11-07 (No-Egress), or B11-08 (capacity/SLO). No acceptance test is marked `PASS` in advance; all 56 organization tests remain `PENDING_SERVER` and Stage11 stays `BLOCKED`.

## Progress checkpoint: one authorized synthetic model completion succeeded — 2026-10-28

The operator reported a single real loopback synthetic completion on source `0ba42a2`: HTTP 200, valid one-field strict JSON object, `finish_reason=stop`, 149ms POST timing, 70 prompt + 10 completion tokens. Source tests (35 on Simorgh) and dry-run also passed. **This retires only the auxiliary "can one synthetic JSON-schema request complete?" uncertainty**, not B11-01..B11-10, the secure product Worker integration, signed model/provenance, production network/data controls, required golden benchmark, load/SLO, approved IAM/KMS or release authorization. The one-request permission was consumed. **Stage11 `BLOCKED` and all 56 mandatory organization tests `PENDING_SERVER`**; Stage12 `NOT_STARTED`. [Evidence](09_stage11_single_inference_smoke.md).

## Stage11 execution dependencies — 2026-10-31

A dependency-ordered [Stage11 closure execution packet](11_stage11_gate_closure_execution.md) now provides Wave 0 organizational approval/limits; Wave 1 immutable model/runtime provenance; Wave 2 real criterion validation and adjudicated dual-model tri-domain gold results; Wave 3 No-Egress/IAM/KMS/log-redaction; Wave 4 protected application/Worker E2E; Wave 5 SLO/Load/Backup/Recovery; Wave 6 independent full 56-ID release-gate review. Each wave identifies original owners and evidence; **no protected step is declared authorized or completed by publishing this packet**.

The repository's production config still has `llm.enabled=false`, `worker.enabled=false` and `http_security.enabled=false`. The secure organizational Worker source resolver is not wired; safe actual integration is therefore a **P0 blocker**, not simply a test-environment switch. One live minimal schema smoke was completed previously; this does not prove the broader `CriterionInference` or enterprise gate. An independent parse confirms 56 unique original Stage11 test IDs in the ledger, not their execution.

**Gate:** all 56 enterprise tests remain `PENDING_SERVER`; Stage11 `BLOCKED`, Stage12 `NOT_STARTED`; no network/model/production actions authorized by this documentation change.

## Right-sized interpretation of B11-01..10 — 2026-10-31

The user's governing engineering preference is **standard, secure, useful production software without unnecessary enterprise infrastructure** (`D-018`). Read the original blocker table as **required *capabilities and test evidence***, not as an obligation to procure a separate physical staging fleet, mandatory Kubernetes, a new corporate SSO/Vault/KMS product, pervasive same-host mTLS, an observability cluster, or a week-long load test. Use the existing internal platform where it meets the same requirements. Full rationale and status per blocker: [Pragmatic Stage11 baseline](../requirements/07_pragmatic_stage11_baseline.md).

- **Still P0:** `B11-06` requires real approved protected-source Worker integration, not a bypass. `B11-02/03` require approved model provenance and quality/criterion evidence; `B11-04/05/07` require real authentication, encryption/key custody and no-egress, not named vendor products; `B11-08` requires measured capacity/recovery against a **real accepted workload**; `B11-01` requires authorization for the protected test operations.
- **Conditional implementation choices:** existing RS256 signed-identity infrastructure may be reused in lieu of adding custom SSO only when a trusted issuer and revocation/key-rollover policy are adequate; existing AES-256-GCM may be reused without buying a separate KMS only with an authorized, tested key-management/rotation/backup plan. A single host and same-host loopback are acceptable only if isolation and SLO/availability requirements actually pass; cross-host links still require validated transport security.
- **Test efficiency:** the original 56 IDs **must all be reconciled**, but can share isolated run IDs and collected evidence when distinct acceptance checks are genuinely covered. The original mandatory two-model Stage11 gate is **not waived**; sequential model comparison may avoid simultaneous GPU loads.
- **Release distinction:** `D-015` formal business/SME sign-off is Stage12, **not** a demand for multiple employer signatures on every Stage11 test. Organizational permission for privileged operations/data/network changes remains a separate absolute prerequisite. All 56 original IDs remain `PENDING_SERVER` and Stage11 `BLOCKED`, Stage12 `NOT_STARTED`.

## B11-06 implementation update — 2026-10-31

The **development/test** protected-source Worker integration gap has been addressed using existing layers and services in commit `e63b2ca`. Repository reads a matching tenant/owner encrypted source + validated published candidate Rubric; injected executor decrypts only under approved development flags and current key version, evaluates with the existing engine, checks original quote/offsets, encrypts details, returns review-only results, and preserves fenced result finalization. Host closes the actual provider client. A real isolated PostgreSQL + signed HTTP + AES-GCM + Worker + **synthetic engine** E2E passed within Stage10 GitHub Actions `41178699423` (full suite 374 passed). Five related GitHub CI workflows succeeded.

**Do not close B11-06 P0 yet:** staging/production deployment still intentionally fail-closed (`PsqlDbContext` only supports isolated development loopback databases), real on-prem model+enterprise identity/key custody E2E and safe deployment must be separately approved and tested. Do not replace the synthetic stub result with real model evidence. Remaining B11-01..10 operational/acceptance evidence is unchanged; all 56 required IDs remain `PENDING_SERVER`, Stage11 `BLOCKED`, Stage12 `NOT_STARTED`. [B11-06 runbook](12_stage11_protected_worker_integration.md).

## B11-06 host-side offline regression result — 2026-10-31

The operator ran the protected Worker and prior Worker unit suites after pulling `c8f10ba` on Simorgh: **36 passed in 0.87s**. This closes uncertainty about Python import/dependency compatibility of these synthetic Worker tests on that host and reinforces **B11-06 offline integration**; it does not close the P0 blocker for corporate secured API → DB → real on-prem LLM E2E, IAM/key lifecycle, or staging deployment. The original 56 mandatory enterprise tests remain `PENDING_SERVER`, Stage11 `BLOCKED`; Stage12 not started.

## Active full-criterion contract smoke did not pass — 2026-10-31

The operator-provided Simorgh output for one approved synthetic on-prem criterion request showed `HTTP 200` but `CRITERION_CONTRACT_UNVERIFIED` and `6047 ms` elapsed; this is **not PASS**. The one-field JSON smoke previously succeeded, but the actual multi-field criterion/evidence/offset contract has **not been demonstrated**. The old diagnostic discarded the cause category, so the blocker cannot be responsibly attributed to vLLM, model, token limit or prompt without additional authorized evidence. The request has occurred and must **not** be automatically retried.

The redacted offline harness now distinguishes broad failure categories for a **future specifically authorized synthetic run**; GitHub Actions `41181109595` passed **90 tests**. This does not close `B11-02/03/06` or change the enterprise 56-ID gate. Stage11 remains `BLOCKED`; Stage12 `NOT_STARTED`. [Evidence and runbook](10_stage11_criterion_contract_smoke.md).

## B11-03 / B11-06: verified failure of strict synthetic quote grounding — 2026-10-31

The operator's second real-model one-shot synthetic criterion smoke returned HTTP 200, 113 completion tokens, 6010ms and `QUOTE_OFFSET_MISMATCH`, so **the full evidence contract is not yet verified**. The underlying Pydantic shape was accepted through the quote-check, but the redacted result cannot distinguish a fabricated/mutated quote from wrong Unicode offsets. No model/infra root cause was assumed; no raw content was requested.

Commit `fd072f1` adds explicit Unicode codepoint source bounds to prompts and fixed-granularity diagnostic categories, preserving strict source equality and no auto-repair. Seven CI workflows passed with mock and isolated DB data, not live-model inference. Original 56 enterprise acceptance IDs are `PENDING_SERVER`; Stage11 `BLOCKED`, Stage12 `NOT_STARTED`. No new actual inference is permitted from the consumed one-request approval. [Runbook](10_stage11_criterion_contract_smoke.md).

## B11-03 / B11-06 update: synthetic real criterion contract now succeeds once — 2026-10-31

After the earlier real `QUOTE_OFFSET_MISMATCH` failure and the targeted prompt+validator correction `fd072f1`, the operator's subsequent **approved single synthetic on-prem vLLM request** returned `PASS_SYNTHETIC_CRITERION_CONTRACT` with 1 exact Unicode quote/offset evidence, valid strict schema, `HTTP 200`, 116 completion tokens and 6449 ms observed elapsed, no retry. Record this as a genuine positive **auxiliary full-criterion compatibility signal**, while retaining earlier negative observations. This reduces uncertainty around the model/schema interface but **does not close** the B11-03 quality/model-comparison or B11-06 protected enterprise E2E blockers: no signed API → encrypted DB → worker → real local model result was run in this request, and no two-model/three-domain expert benchmark, model provenance, enforceable No-Egress or on-prem recovery evidence exists. No operational approval for further inference is implied. All 56 mandatory test IDs remain `PENDING_SERVER`; Stage11 `BLOCKED`, Stage12 `NOT_STARTED`.

## Shared existing vLLM reuse safety — conditional proposal, 2026-10-31

The user prefers sharing already running internal inference models rather than disturbing other projects with a second loaded model. This is **technically possible through existing provider configuration**, but the organization's serving-model identity, entitlement, runtime capacity and safe multi-tenant scheduling are **unverified**. The earlier successful one-shot CriterionInference request was real but **does not prove zero impact** on competing projects. A past 24-GiB GPU snapshot already showed 18.8 GiB used. **Do not reload models, restart shared containers, open undisclosed ports or silently turn on application/Worker flags.** Read-only existing endpoint model count/GPU observation, service-owner resource ceilings, baseline and enforceable stop criteria are necessary first. [Runbook](13_stage11_shared_vllm_reuse.md). Retain all B11 blockers and 56 `PENDING_SERVER` IDs; Stage11 `BLOCKED`.

## Updated ownership boundary for GPU-free product completion — 2026-11-02 (D-020)

The user has explicitly narrowed **our deliverable** to a secure, testable, deployable **text-evaluation application** demonstrated on the temporary shared server and handed over to the organization. Organization-wide SSO provisioning, external firewall/No-Egress policy enforcement, enterprise KMS/secret custody, production platform controls and final organizational deployment/security certification belong to the **recipient organization**, not this engineering team's software build. This is an ownership transfer, **not a claim that those protections are unnecessary or have passed**; their integration prerequisites and outstanding evidence must be described in the handover.

Product-owned blockers still include validated API and authorization behavior, protected-source Worker → local model → grounded report, Persian three-domain quality and comparison protocol, reproducible model/runtime metadata, expected workload reliability, meaningful error cases, and a working documented installation. The user has stopped vLLM because the shared GPU is temporarily allocated to a different project. No shared-server changes, model start, live inference or production operations are performed in this GPU-free phase.

**GPU-free progress:** `626e9e8` prevents accepting internally inconsistent rubric-weighted coverage or result status; negative tests and real isolated PostgreSQL + signed API + encrypted source + Worker synthetic-engine E2E for all three domains passed in GitHub Actions run [`41403832886`](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/41403832886), with **417 full-suite pytest passes**. Tests use zero GPU.

**Next sequence:** continue offline input/validation/report and adversarial-contract regressions on isolated CI, draft the minimal install/model-switching handover instructions, then—after the user releases the GPU—run separately approved bounded inference and real-model whole-path tests. Maintain a one-to-one classification for all original **56** acceptance IDs into `PRODUCT_TEST` or `ORGANIZATION_HANDOVER` with owner/evidence required. None are automatically marked PASS by reclassification. Current Stage11 `BLOCKED` until revised product gate and real-model tests pass; Stage12 `NOT_STARTED`.

## Stage11 product versus organization acceptance-owner proposal — 2026-11-02

Following user direction D-020, the [56-ID ownership matrix](14_stage11_product_handoff_scope_matrix.md) proposes **40 product-owned tests** and **16 recipient-owned organization test oracles**. Original 56 test IDs, the complete requirement descriptions and all original `PENDING_SERVER` statuses are unchanged. Mixed requirements retain both product guard test assertions and recipient-specific deployment obligations; an ownership change does not constitute a successful test or official Stage11 gate waiver. Stage11 remains `BLOCKED` until applicable product gates are verified on the real temporary server and the revised acceptance scope is expressly accepted.

## Stage11 GPU-free product source audit and installation handoff — 2026-11-02

[Runbook](../deployment/11_gpu_free_preparation_and_handoff.md) and [priority gap review](15_stage11_product_gap_review.md) now document the verified startup limits and operator-safe no-GPU commands. No working container image, Docker Compose topology, non-development PostgreSQL runtime configuration, credential material or shared server changes have been claimed or created.

**Newly explicit product P0 blockers:** `G11-P01` (secure non-test-only runtime/distribution), `G11-P02` (real signed API -> encrypted PostgreSQL -> Worker -> local vLLM E2E), `G11-P03` (three-domain model quality/second-candidate policy), and `G11-P04` (decision on exposing/persisting provisional overall scores versus reviewer-only reporting). G11-P01/P04 are suitable for further development without GPU once their configuration/report policy is agreed; G11-P02/P03 need a future authorized GPU window. Exact other gaps and acceptance evidence are tracked in the review document. Organization-owned SSO, KMS, firewall, retention and operational Go-Live checks are listed for recipient handoff but **not** marked PASS.

The static runbook work itself executed no new pytest, CI, PostgreSQL or model call. Previously observed GitHub Actions `41405074852` completed with 424 synthetic/offline tests; operator-reported Simorgh runs had 66 and 16 offline PASS. The original 56-ID ledger and Stage11 `BLOCKED`, Stage12 `NOT_STARTED` remain unchanged.

## Stage11 — offline isolated startup and provisional scoring update, 2026-11-02

Implemented and regression-tested a zero-network configuration preflight for separately owner-provisioned private development settings, strict test-only PostgreSQL DSN, JWT and AES key references, and single-concurrent Worker/LLM policy. An opt-in PostgreSQL 17-only Compose manifest is present but **not launched**; the actual supervised API + Worker with real model remains unexecuted. `G11-P01` is **PARTIAL**, not closed.

Signed/report-scoped readback now calculates a **provisional candidate** score from authenticated persisted encrypted criterion details and the pinned technical Rubric, including historical `retired` versions. No official grade is persisted or published; `OD-04` business rounding/applicability/review policy remains OPEN, so `G11-P04` is **PARTIAL**. CI Stage10 `41410409946` **453 passed** in isolated PostgreSQL, and preflight `41410247714` **59 passed**. These do not prove a running on-host Docker/application deployment or real inference accuracy. Stage11 `BLOCKED`, Stage12 `NOT_STARTED`. Original 56 acceptance IDs remain traceable and are not automatically upgraded to `PASSED`.

## Stage11 verified independent-process synthetic E2E, 2026-11-02

The absence of a real API+Worker subprocess demonstration is now partially addressed in **isolated GitHub CI**: [run 41420824477](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/41420824477) succeeded with real FastAPI and Worker child processes on Postgres 17 plus a synthetic loopback model stub (**focused 1 PASS; full 460 PASS, 1 intended SKIP**). A guarded opt-in no-GPU on-host runner exists; its actual Docker provisioning and execution on Simorgh remains `PENDING_OPERATOR` and no production or shared server settings were changed.

This does **not** close `G11-P01` deployment packaging/host readiness, `G11-P02` real local vLLM whole-path test, `G11-P03` expert-reviewed model quality or `OD-04` official scoring policy. Stage11 stays `BLOCKED`, Stage12 `NOT_STARTED`. [Detailed evidence](16_stage11_isolated_process_e2e.md).

## Stage11 isolated Compose connectivity defect — 2026-11-02

Simorgh operator's opted-in process E2E at `4190150` failed after stopping its own Docker test DB; this is an observed `FAILED_USER_SERVER`, not a PASS. The underlying `internal:true` Compose host-connectivity failure was independently reproduced in [GitHub CI `41424875201`](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/41424875201) at `postgres_readiness`. A test-only ordinary Docker bridge with loopback-only host publication fixed the CI scenario: [CI `41425225692`](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/41425225692) `SUCCESS`, **465 passed, 1 skip**, real Docker/Alembic/API/Worker synthetic-only E2E successful. **Repaired on-host test remains `PENDING_OPERATOR`**; inherited failed-run test volume intentionally retained. Standard bridge does not prove no-egress: all data/keys were synthetic and no real model was contacted. Product release gate still `BLOCKED`.

## Stage11 — corrected Simorgh isolated process E2E now passed (2026-11-02)

The operator reran repaired source `43dd97c` on Simorgh and reported **13 offline tests PASSED** plus the actual isolated Docker PostgreSQL → Alembic → independent FastAPI/Worker → synthetic local model path reporting **`ISOLATED_PROCESS_E2E_PASS`, GPU requests = 0**. Test project `tes-stage11-f045d3ff2cdd` was stopped with its Volume retained. The prior failure `tes-stage11-413cbc50dfe4` remains in historical evidence, not erased.

**Closed only:** the previously pending **operator execution of the repaired synthetic isolated process test**. **Not closed:** secure production-capable packaging (`G11-P01`), real vLLM GPU whole-path inference (`G11-P02`), expert Persian benchmark (`G11-P03`), corporate no-egress/IAM/KMS/backup, approved official score policy (`OD-04`). This Docker test bridge is not a corporate no-egress control. Original 56 Stage11 IDs remain under the authoritative ledger, Stage11 `BLOCKED`, Stage12 `NOT_STARTED`.

## Stage11 live model evaluation progression — 2026-11-03

The shared Simorgh vLLM has returned **one guided real-model** `CriterionInference` with HTTP 200, schema+quote offset validation, score 3 (explicitly requested in prompt) and one verified quote, 225 tokens. This removes only the **simple real-model structured response** uncertainty. Independent scoring, evidence relevance, expert labels, end-to-end encrypted API/Worker/vLLM/DB, model artifact attestations, network controls and performance acceptance remain blocking.

A bounded unforced three-domain probe has been committed, with [CI `41639035765`](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/41639035765) **59+12 passing offline tests** and default no-network behavior. Live GPU execution remains `PENDING_OPERATOR`. The original 56 enterprise test IDs and Stage11 `BLOCKED` / Stage12 `NOT_STARTED` must not be changed by offline or guided-contract evidence. Details: [runbook](17_stage11_real_model_three_domain_probe.md).

## Stage11 actual unforced shared-model tri-domain probe failure — 2026-11-03

Simorgh operator executed the live three-domain synthetic probe and observed overall **`REAL_MODEL_THREE_DOMAIN_CONTRACT_PARTIAL_FAILURE`**. The speech criterion legally abstained (valid schema, no score/evidence); the media criterion hit `LLM_CIRCUIT_OPEN` after 45.007s; the research criterion short-circuited in 1ms because the breaker was already open. The upstream failure type was not logged, so it is **not** proven to be a timeout despite close alignment with the 45-second limit. Provider's current one-failure breaker makes a single timeout/429/5xx block later calls; the next engineering task is safe categorical first-failure observability and avoiding redundant calls into an open circuit. No vLLM/DB settings, production data or shared GPU processes were modified by the assistant.

**Release implication:** neither autonomous Persian scoring nor two subsequent criterion evaluations passed. This does not close `G11-P02/P03` or any unmeasured real-model/quality/security gate. Stage11 remains `BLOCKED`, Stage12 `NOT_STARTED`. See [test evidence](02_software_test_results.md) and [probe runbook](17_stage11_real_model_three_domain_probe.md).

## 2026-11-04 — critical-path reprioritization, Stage11 image candidate

The operator's latest synthetic CPU XGrammar study already
localized expensive mask fills to the fixed `reason` string
region, but does not establish the effective live backend
or actual service overhead; repeating isolated CPU traces
is lower priority than runtime provenance and real
protected-application integration.

To advance the software-owned G11-P01/P05 work without
touching the shared server, source now includes an
**API-only image build candidate** with a nonroot process
and fail-closed defaults, plus opt-in CI packaging/import
checks. It is intentionally **NOT** an approved deployment:
the app's loopback-only, development/test-DB, disabled
HTTP/Worker/LLM gates are unchanged. A pinned base
**tag** is not an approved signed immutable digest.
Full supply chain, private distribution, signed
API+Worker+real-model E2E and security approvals
remain unresolved. Status: G11-P01 BLOCKED,
G11-P05 PARTIAL_PENDING_CI.

Next owner actions in dependency order: authorize bounded
workload/stop window, privately attest actual loaded
model/tokenizer/backend, approve one signed full-path
synthetic GPU model test, then run expert-labeled tri-domain
quality and capacity/security gates. See
`docs/deployment/12_stage11_candidate_image.md`.
No Stage11 mandatory test ID upgraded to PASS.

## 2026-11-04 — image candidate now CI verified, not deployed

[Stage11 preflight workflow 41832434846](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/41832434846)
SUCCESS: **59** Stage11 safety tests, **215**
focused tests, actual restricted API image build,
real API loopback health HTTP 200 and Worker
default-deny. This advances G11-P05 to
`PARTIAL_CI_VERIFIED`. The app's intentional
development/test-DB and disabled-model/Worker
guards were not weakened. G11-P01 secure deployable
runtime remains P0 **BLOCKED**; live model/backend
identity still UNVERIFIED; G11-P02/03 and original
mandatory Stage11 acceptance gates remain
PENDING_SERVER. Do not publish the image or
claim production readiness on this evidence.

## 2026-11-04 — bounded requester approval, server action still owner-gated

Requester consent for the next bounded synthetic GPU request
has been provided, but the shared vLLM owner/resource window
and serving-artifact/active-backend provenance are not yet
verified. The existing single-domain criterion probe can make
only one media criterion request, 512 completion tokens,
one concurrent request, no retry and 45s provider timeout.
Before it, an approved read-only /v1/models and container
metadata preflight must pass. Full-domain requests and
unconstrained A/B probes are outside this consent scope.
The assistant has **not executed** a GPU request or
accessed Simorgh. Runbook:
`docs/verification/19_stage11_owner_approved_single_live_probe.md`.
Stage11 BLOCKED, Stage12 NOT_STARTED; mandatory gates
and real model/quality/provenance/No-Egress tests remain open.

## 2026-11-04 — vLLM timeout attribution / read-only phases

The one observed full media criterion timed out at
45072ms with no complete HTTP payload.
Its historical shared Prometheus counters do not
identify that request's queue/prefill/decode latency.
The official vLLM v0.10.2 exporter documents relevant
histograms but a **new single exporter snapshot cannot
recover a request-specific historical timeline**.
A read-only, redacted Stage11 local phase-metric
inventory has been prepared to check exporter
availability and global sample values. This is
not an inference request or No-Egress/quality evidence.

Critical path: authorized owner access to pre-existing
per-request timing/abort and effective backend evidence,
if retained; otherwise mark the old decomposition
UNRECOVERABLE and obtain a new separately scoped GPU
test approval *before* any instrumented inference.
No status changes to product and 56-ID gate.
Stage11 BLOCKED; Stage12 NOT_STARTED.

## 2026-11-04 — phase metric exporter observed, attribution remains blocked

On Simorgh, the opt-in **one read-only**
local phase inventory returned shared
queue/prefill/decode/inference/E2E histogram
summaries and current queue gauges without
inference. All main histogram counts were
6; TTFT count was **12**. For the six
reported shared-service samples, decode
sum **62.235655s** of E2E **63.618374s**
(~97.8%). No historical request-specific
timeline can be extracted from this
later exporter snapshot. The queue gauge
was 0 only at sampling time; this is not
proof about previous queuing. The media
request's **45072ms timeout** remains
unexplained at phase level. The remaining
blocker is authorized historical per-request
timing/cancellation evidence and effective
backend/model provenance from the service
owner, or marking unavailable historical
evidence UNRECOVERABLE. GPU test consent
already consumed; no new GPU request.
Stage11 BLOCKED, Stage12 NOT_STARTED.

## 2026-11-04 — local tracing services not found; remote evidence unresolved

Operator's read-only Docker/systemd/process-name
search returned `CHECKED` for each source and
`NOT_SEEN` for Jaeger, Tempo, OpenTelemetry,
Zipkin, Grafana Alloy, Prometheus and Grafana.
No inference or service configuration change.
This is **not** an enterprise-wide trace
retention test. A local vLLM exporter still
exists at `/metrics`, but supplies shared
aggregates, not the historical request timeline.

Remaining owner dependency: identify whether
an **approved remote** tracing/audit or gateway
sink kept per-request timestamps and disconnect/
cancellation status. If not retained after
proper verification, mark the prior 45.072s
phase split `UNRECOVERABLE`; otherwise
extract only approved redacted phase durations
and check request attribution locally.
Stage11 `BLOCKED`, Stage12 `NOT_STARTED`.

## 2026-11-05 — repeat single-media live timeout, no contract verdict

The operator fast-forwarded the Simorgh checkout to `465b42c` and ran an offline focused preflight: **68 passed in 0.34s**. A read-only point-in-time `nvidia-smi` sample showed GPU index 0 at 0% utilization, 19,601/24,576 MiB memory used; this is **not** utilization measured while inference was running. The bounded container/loopback metadata check found the existing container running, vLLM package version `0.10.2`, and one advertised model with identity/hash/license **unverified**.

The operator then executed exactly **one synthetic** `media_message_clarity` request with the existing fixed `--execute-live --domain media --disable-thinking --diagnostics --max-output-tokens 512` path. Outcome: `contract=failed`, `LLM_CIRCUIT_OPEN`, sanitized `failure_kind=REQUEST_TIMEOUT`, elapsed **45,046 ms**, **zero retries**, one criterion attempted, and no complete response (`finish_reason=UNAVAILABLE`, `json_syntax=UNAVAILABLE`, `reported_usage=null`). This **does not** prove invalid model JSON, an incorrect score, or insufficient Persian evaluation quality; the model failed to deliver a complete response within the request deadline.

The before/after exporter deltas included **+402 shared generation tokens**, +401 shared inter-token latency samples (44.963347 seconds summed), +635 shared prompt tokens, no preemptions recorded, and no newly completed request-phase histogram samples. All exporter deltas are `SHARED_SERVICE_UNATTRIBUTED`, potentially mixing other traffic; they cannot be used to prove this request's token rate, queue/decode duration, cancellation behavior, backend choice or GPU saturation. The `num_requests_running` delta is a difference of global gauge snapshots, **not** a per-request trace. An idle GPU point sample before the test is not a live load measurement.

**Immediate priority under today's limited server access:** secure authorization/limits from the shared vLLM owner; privately establish the actually served model/tokenizer/backend, retained request-level lifecycle/abort evidence if available, and a non-disruptive GPU/resource baseline **before** any new experiment. Do **not** repeat the 45-second POST, raise timeouts/output cap, restart/change the shared model, install a new monitoring stack or publish private logs on the consumed single-request permission. Model output correctness/three-domain quality, GPU capacity, real E2E and Stage11 original acceptance items remain `PENDING_SERVER`. **Stage11 = BLOCKED; Stage12 = NOT_STARTED**.

## 2026-11-05 — authorized 256-token media diagnostic: completed response, incomplete contract

The Simorgh operator ran the existing fixed synthetic `media_message_clarity` probe once with `--execute-live --domain media --disable-thinking --diagnostics --max-output-tokens 256`. The preceding dry-run returned `DRY_RUN_NO_NETWORK`. One opt-in live criterion POST was attempted, with zero retries and concurrency one. The process exited `PROBE_EXIT=2`, correctly indicating failure. **No valid rubric/evidence/JSON contract was produced**: the server reported `finish_reason=length`, `json_syntax=invalid`, `completion_tokens=256`, `prompt_tokens=635`, `total_tokens=891`; the strict provider returned `LLM_INCOMPLETE_GENERATION`. Wall time for the criterion was **29,145 ms**. This completed upstream HTTP request is fundamentally different from the prior 45,046ms incomplete-response timeout, but **neither is an accepted assessment**.

The bounded before/after **shared-service** vLLM exporter deltas were: request E2E count +1 and sum **29.106277s**, decode count +1 and sum **29.070515s**, prefill count +1 and sum **0.032774s**, queue count +1 and sum **0.000094s**, inference count +1 and sum **29.103289s**, first-token count +1 and sum **0.035884s**, generation tokens +256 and inter-token samples +255 (sum **29.070515s**), prompt tokens +635, preemptions +0. There was exactly one completed-request histogram sample in this observation interval and reported usage matches the aggregate counts, **supporting but not proving** attribution exclusively to this request on a shared instance. The apparent output generation throughput from the reported decode sum is approximately **8.8 tokens/s** (256/29.070515), **not a validated isolated per-request benchmark or throughput SLO**. The sampled exporter data point to output decoding as the dominant **observed interval** cost rather than queueing or prefill. They do not independently identify whether this comes from CPU guided-grammar overhead, GPU scheduling, model generation, concurrent tenant load or a specific runtime backend.

While the probe was running, the operator's 4-second-interval GPU snapshots reported utilization **0%** or **8%** and constant reported allocated memory **19,601/24,576 MiB**. These sparse instantaneous samples make sustained GPU saturation less evident but do not establish CPU-bound XGrammar execution, rule out short GPU kernels or prove exclusive GPU ownership. No additional inference or live profiling was performed by the assistant. The cumulative `num_requests_running`/`waiting` gauge deltas are **snapshot differences**, not request counts or queue traces.

**Product implication and stop rule:** raising output cap to 512 under the existing 45s timeout is not an evidence-based fix; reducing the output budget to 256 terminates generation but truncates the complete strict schema, so it is also **not** a production fix. Keep strong schema, evidence, score and quote-offset validation intact; do not accept partial JSON, remove rubric-required information, automatically retry, infer AI quality or alter shared vLLM/container settings. Owner-approved next steps should be strictly prioritized: preserve the current diagnostic record, verify effective serving backend/model/tokenizer **privately**, evaluate a bounded non-production compact-output hypothesis with offline fixture/schema tests **before** any additional GPU POST, then—only if explicitly re-authorized with a resource ceiling—measure both strict contract completion and phase timing in a controlled test. Stage11 remains `BLOCKED`, original live-model/three-domain/quality/security/E2E gates `PENDING_SERVER`, Stage12 `NOT_STARTED`.

## 2026-11-05 — compact-response prompt-only engineering verification

The Stage11 diagnostic now supports a separately gated `--compact-response`
variant. Its only change to the rubric request is extra concision guidance;
provider JSON Schema and exact source quote/offset validator are unchanged,
standard production path stays default. In GitHub Actions
[41990803105](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/41990803105),
59 safety and 241 relevant offline tests passed, along with the networkless
API candidate image check. This is a software-only verification, **not**
performance/accuracy acceptance. One real bounded model POST to compare
speed and full strict output is `PENDING_SERVER` and requires a valid
shared-owner permission/resource window. No repeat retries on an incomplete
contract. Stage11 `BLOCKED`, Stage12 `NOT_STARTED`.

## 2026-11-05 — real compact-response single media criterion failed schema validation

**Observed by Simorgh operator, not assistant-executed:** after fast-forward `8006a60`, 146 local focused tests passed; the optional compact prompt's default dry-run was safe. Exactly one opt-in synthetic media criterion POST returned `finish_reason=stop`, syntactically valid JSON, **428 completion tokens**, **739 prompt tokens**, **31,143ms** criterion duration, but the strict application decoder raised `LLM_SCHEMA_REJECTED` and probe exited 2. **HTTP completion/JSON syntax are not proof of assessment validity.** The redacted output does not identify which Pydantic/schema/evidence check failed, so do not assume wrong offsets, fabricated quotes, status conflicts or a particular backend cause.

Shared vLLM phase histograms for the window added one E2E sample of 31.103686s and decode sample of 30.983111s, prefill 0.118173s, queue 0.000531s, with +428 shared generation tokens; attribution is not strictly isolated on a shared service. This is one negative criterion-contract example and no validated output quality or SLO. No GPU restart, new model, secret, firewall or production configuration change reported.

**Targeted software fix:** Stage11-only diagnostic `10c8a743` classifies subsequent `LLM_SCHEMA_REJECTED` into a fixed safe category while reusing the exact strict validator and emitting neither raw response nor error messages. [CI 41992600596](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/41992600596) succeeded with **59 safety and 249 focused synthetic tests** and networkless image tests. No historical per-category result can be recovered from the prior sanitized log, and **no new live test has been run**. Further model POST needs fresh shared-owner permission/resource ceiling; never auto-retry. Stage11 `BLOCKED`; original enterprise gates `PENDING_SERVER`; Stage12 `NOT_STARTED`.

## 2026-11-05 — compact criterion completes but evidence offset invalid

The Simorgh operator pulled through `428b3fc` and ran focused local
software tests: **154 passed in 1.30s**. One separately authorized synthetic
`media_message_clarity` real vLLM call, using the strict-schema compact
prompt (512 max completion tokens; no retries), completed with
`finish_reason=stop`, valid JSON syntax, **428 completion tokens**, and
**31,034ms** criterion wall time. The real application rejected it with
`LLM_SCHEMA_REJECTED` / `EVIDENCE_OFFSET_INVALID`, exit code 2.
This fixed category means the model-provided evidence quote was found
somewhere in the original synthetic text but the provided offset range
did not correspond exactly. Neither the quote nor the offsets were
exposed in logs. **No valid grounded criterion or approved score resulted.**

The before/after **shared-service** exporter showed +1 completed E2E
sample (30.995317s), +1 decode sample (30.956226s), prefill 0.036045s,
queue 0.000198s, +428 generated tokens, and no recorded preemptions.
These are shared aggregate deltas, not independently isolated per-request
phase traces. No GPU utilization at execution time was supplied.

**Targeted engineering response:** rather than repairing a generated offset
or weakening strict quote-equality checks, a Stage11-only
`--indexed-evidence` prompt experiment constructs short exact original-
source quote/start/end triples using Python Unicode codepoint offsets;
it is limited to the synthetic media diagnostic and requires compact,
non-thinking, single-domain and bounded diagnostics flags. Any model output
must still pass the same `CriterionInference` and original-evidence
validator; unsupported evidence must be rejected or abstained.
This is NOT a production fix or demonstration of free-form evidence location.

Source commits `d1e70a4`, `85236a9`; GitHub Actions
[41994261909](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/41994261909)
**SUCCESS**: 59 offline safety checks and 260 focused synthetic/provider
checks passed; the candidate container build/networkless health checks
also passed. None involved live inference. **Live indexed-evidence
criterion accuracy/latency remains PENDING_SERVER**, further GPU use
requires a fresh owner-approved one-shot resource window, with no automatic
repeat of the prior request. Stage11 `BLOCKED`, Stage12 `NOT_STARTED`;
original 56 mandatory acceptance checks unchanged.

## 2026-11-05 — indexed-offset failure and quote-only candidate CI

Operator provided actual Simorgh follow-up after pulling current `main`: **165 focused software tests PASS in 1.33s**, a no-network indexed-evidence dry-run, and exactly one further authorized synthetic `media_message_clarity` request. The indexed variant finished after **31,018ms** with `finish_reason=stop`, syntax-valid JSON, 419 completion/987 prompt tokens, yet `LLM_SCHEMA_REJECTED` / `EVIDENCE_OFFSET_INVALID` (exit 2). A one-sample increment in **shared-service** metrics had E2E **30.978029s**, decode **30.942628s**, prefill **0.033472s**, queue **0.000096s**. These are not isolated request traces and cannot prove throughput improvement. Providing model-visible precomputed quote/offset anchors did not make the model's generated offsets valid on this sample. **No accepted evidence or score was produced.**

The next engineering candidate **changes only a Stage11 experimental model-side contract**: `--quote-only-evidence` asks the model for an exact quote and source kind, never offsets. The local Python diagnostic derives codepoint ranges from the unchanged original text **only for unique exact matches**, rejects missing/ambiguous quotes or model-supplied offsets, and feeds the completed result through the **unchanged** strict `CriterionInference` and criterion validator. It does not repair untrusted generated offsets, change production DI, relax validation or establish semantic evidence relevance. This tests whether deterministic offset derivation avoids the specific observed model counting failure.

Commits `153602cc`; [GitHub Actions 41996511432](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/41996511432): **SUCCESS**, 59 safety checks, 276 focused synthetic/provider tests, candidate container image/startup checks passed. Live quote-only behavior, model quality, authorization, provenance, three-domain E2E/No-Egress and mandatory Stage11 gates remain **PENDING_SERVER**. **A new GPU request requires fresh explicit shared owner authorization/resource ceiling.** No new GPU request was executed by the assistant. Stage11 `BLOCKED`, Stage12 `NOT_STARTED`.

## 2026-11-05 — media quote-only experimental criterion valid (not release-ready)

The Simorgh operator ran **181 focused offline tests PASS (1.43s)** and the dry-run of the new quote-only diagnostic, then performed **exactly one** separately authorized synthetic `media_message_clarity` inference. The experimental quote-only model wire schema + deterministic Python unique exact quote anchoring returned **`contract=valid`**, **`status=assessed`**, one fully matched original source evidence span and **provisional score 2/5**, elapsed **31,700ms**, exit code `0`, `finish_reason=stop`, 315 completion / 782 prompt tokens. This is a **single media criterion contract**, not the full 3-domain quality gate, a production-path integration test, or expert correctness. Legacy status `REAL_MODEL_THREE_DOMAIN_CONTRACT_PASS` was misleading because `requests_planned=1`; follow-up code now labels such outcomes `REAL_MODEL_SINGLE_DOMAIN_CONTRACT_PASS` and reserves the three-domain label for all-three runs.

Shared vLLM exporter deltas for that window: one completed E2E histogram sample **31.659440s**, decode **31.415452s**, prefill **0.199588s**, queue **0.042499s**. They are shared snapshots, not per-request trace evidence; decoding dominates the observed interval and **the speed bottleneck is still open**. Quote-only output validity is not an approved score or evidence semantic relevance proof.

Stage11-only CLI now permits the same single-criterion quote-only diagnostic for `speech` and `research` in **separately authorized one-shot GPU windows** with existing 45s deadline, max512 tokens and zero retries. [GitHub Actions 41998455483](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/41998455483) **SUCCESS**: 59 safety tests and 287 focused synthetic/provider tests passed, plus API candidate image checks. No speech/research real model request or official multi-domain Golden Benchmark has yet occurred; actual model/tokenizer provenance, security No-Egress, API/Worker/DB/model E2E, second-model comparison and original mandatory gates remain **PENDING_SERVER**. **Stage11 BLOCKED; Stage12 NOT_STARTED**.


## 2026-11-05 — speech criterion passes; research rejects full quote-only schema

The operator fast-forwarded the Simorgh checkout to `38e5ea9`
and ran **192 focused offline tests PASS in 1.44s**. Two
separately owner-approved synthetic quote-only criterion requests
were attempted, each with max 512 generated tokens, timeout 45s,
concurrency 1, zero retries:

- **speech / speech_clarity:** `REAL_MODEL_SINGLE_DOMAIN_CONTRACT_PASS`,
  `contract=valid`, `status=assessed`, provisional score 4/5,
  one exact source-quote evidence span, elapsed **18,370ms**,
  output 283 tokens, `SPEECH_EXIT=0`. Its shared exporter
  E2E/decoding increment: 18.327647s / 18.139260s.
- **research / research_academic_writing:**
  `REAL_MODEL_SINGLE_DOMAIN_CONTRACT_FAILURE`,
  `LLM_SCHEMA_REJECTED`, `SCHEMA_MISSING_OR_INVALID_FIELD`,
  elapsed **36,029ms**, output 296 tokens,
  `finish_reason=stop`, JSON syntax valid, `RESEARCH_EXIT=2`.
  Its shared exporter E2E/decoding increment:
  35.987432s / 35.799262s. No accepted score/evidence.

Together with the earlier single media result, **two of three
single-criterion synthetic contract probes are valid in the
Stage11-only experimental quote-only mode**. These three separate
samples are not a true three-domain Golden Dataset benchmark;
quality, relevance, SLO, real model provenance, E2E and security
gates remain PENDING_SERVER. Each global Prometheus metric
interval is `SHARED_SERVICE_UNATTRIBUTED`, not a request trace.

The research failure category is **not a root cause**: the
quote-only experimental conversion currently maps multiple
Pydantic field, business rule and envelope errors to
`SCHEMA_MISSING_OR_INVALID_FIELD`. No raw model response
was retained and no definitive failing field can be recovered.
No evidence supports changing the Rubric, loosening validators
or correcting an unknown output. An offline-only category
refinement now reports safe, static schema field identifiers,
model-level rule failures, duplicate keys and wrong criteria
without emitting private input, model output or exception
messages. A future GPU trial requires another fresh owner-
approved single-request budget and must stop on failure.

## 2026-11-05 — research validator field taxonomy offline CI verified

A follow-up Stage11-only diagnostic improvement in commit
`edc551e00647a217b5dc09b593bce0cdd41889fa` classifies
quote-only conversion failures by fixed, allowlisted Pydantic
field or model-level rule and specific known JSON/criterion
errors. It does not retain/expose responses, input text,
exception messages, scoring evidence or private paths, and does not
relax the final strict `CriterionInference` validator.
[GitHub Actions 42000047038](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/42000047038)
**SUCCESS**: 59 existing safety tests and 298 focused
synthetic/provider tests passed; networkless candidate image
checks passed. No actual new GPU inference, and research's
historical failing field remains **UNAVAILABLE**. The next
optional, separately authorized one-shot research request
would test this new taxonomy, **not guarantee a valid result**.
Stage11 `BLOCKED`; Stage12 `NOT_STARTED`.


## 2026-11-05 — repeated research rule failure, classification still needed

Simorgh operator updated to `23ff611`, ran **203 focused offline tests PASS
(1.50s)** and one separately authorized synthetic `research_academic_writing`
quote-only experiment with strict final validation. The model returned a
complete HTTP response, `finish_reason=stop`, JSON syntax valid,
**296 output / 778 prompt tokens**, one criterion attempt, zero retries,
**35,987ms** wall time and `RESEARCH_EXIT=2`.
The application returned `LLM_SCHEMA_REJECTED` with fixed category
`MODEL_RULE_REJECTED`; no score/evidence accepted. Shared vLLM metric
deltas included one E2E completion of 35.946048s, decoding 35.909974s,
prefill 0.033930s, queue 0.000192s and +296 generated tokens;
attribution `SHARED_SERVICE_UNATTRIBUTED` and effective backend still
unverified. Repeated 296-token output suggests consistency of the
sample under deterministic settings, not an audited guarantee.

`MODEL_RULE_REJECTED` narrows the failure to final Pydantic root
constraints but does **not** identify which rule. The four existing
root conditions are: assessed without score/evidence, abstention
carrying score/evidence, blank reason, or invalid comment entries.
The earlier sanitized trace contains no model content or rule subtype;
do not infer one, fabricate a score, change rubric thresholds, or
relax strict verification. A Stage11-only diagnostic classifier
now matches the same structural root predicates in memory and
returns only fixed categories; normal production schema/decoder
remain unchanged. No new GPU or inference request was executed
by assistant. Any further probe requires distinct owner-approved
shared-GPU one-shot window, with stop limits. Stage11 `BLOCKED`,
Stage12 `NOT_STARTED`; research actual contract remains FAIL.

## 2026-11-05 — research root-rule diagnostic CI verified

The actual Simorgh operator-run research test (checkout `23ff611`) completed one **synthetic** strict quote-only `research_academic_writing` request with JSON syntax valid, `finish_reason=stop`, **296 completion tokens**, **35,987ms** and `LLM_SCHEMA_REJECTED/MODEL_RULE_REJECTED`; operator's 203 local focused tests passed. No accepted criterion output exists. Research is still **FAIL**; the precise rule for that historical response is **UNAVAILABLE** because no raw response was retained (and private content must not be published). The root Pydantic rule family covers assessed-without-score/evidence, abstention-with-score/evidence, blank reason and invalid comments, but no particular branch has yet been confirmed.

Stage11 diagnostic-only code in `695ce146` and regression correction `cb7f9992` classify those fixed root-rule branches from in-memory structural predicates and report only allowlisted names. The existing production Pydantic `CriterionInference`, strict quote validation, score logic and model runtime are **unchanged**. Initial [CI 42003065215](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/42003065215) had 1 failed old expectation (308 passed); the follow-up updated the test to expect the new valid category. [CI 42003194641](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/42003194641) **SUCCESS**: **59 safety tests**, **309 focused synthetic/provider tests**, candidate container build and networkless startup tests PASS. No new GPU model requests in CI or by assistant. Another actual research run would consume a fresh owner-approved one-shot window; it is **not authorized by these CI results**. Do not automatically retry the same failing request. Stage11 **BLOCKED**, Stage12 **NOT_STARTED**; expert quality, performance capacity, model provenance, No-Egress and real end-to-end gates still **PENDING_SERVER**.

## 2026-11-05 — targeted research abstention prompt offline CI and owner-gated live test

**Operator-reported Simorgh observation:** after pulling to `9b4ec67`, **214 focused local tests PASS in 1.53s**. One further authorized synthetic research criterion request (research / quote-only, max 512 completion tokens, no retries) finished `stop`, valid JSON, **296 generated tokens**, **35,887ms**, but the strict typed contract failed: `LLM_SCHEMA_REJECTED` with `MODEL_RULE_ABSTENTION_HAS_SCORE_OR_EVIDENCE`; exit 2. The reply used `not_assessed` with a non-null score and/or nonempty evidence; the safe taxonomy does not expose which. No accepted score or evidence. Shared exporter delta for that interval: +1 completed E2E sample **35.843329s**, decoding **35.807389s**, prefill **0.033190s**, queue **0.000099s**, and +296 generated tokens. Attribution remains `SHARED_SERVICE_UNATTRIBUTED` and cannot prove a serving phase's exclusive request cost. The independent `text-similarity/app` command is not part of this repository or Stage11 gate evidence and was not modified.

**Targeted Stage11-only fix:** opt-in `--research-consistent-status` sends an explicit mutually exclusive system-prompt choice for `assessed` (integer score + original supported quotes) versus `not_assessed` (null score + empty evidence, informative reason). It preserves the existing quote-only experimental wire JSON Schema, production final Pydantic response validator, rubric/semantic review, codepoint quote mapping, safe error taxonomy, no external egress and current production path. **No automatic status/score/evidence mutation or acceptance of contradictory output.** A narrow offline mock regression exercises both valid branches and invalid combinations. This is a prompt hypothesis; no real-model improvement is proven.

Commits `94fe028c` and `f370e68f`. First [CI 42009010683](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/42009010683) FAILED during test collection because a newly written test contained an extra closing bracket. This syntax defect was corrected immediately; [CI 42009148620](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/42009148620) **SUCCESS**: **59 safety** and **320 relevant offline synthetic/provider tests** passed, candidate container build and networkless checks passed. No real GPU call for the new variant has been executed. Any next attempt requires a **new, explicit, owner-approved, one-request resource window**; stop on failure, no retries. Stage11 `BLOCKED`, Stage12 `NOT_STARTED`. Multi-domain expert quality, model artifact attestation, No-Egress, full API/Worker/DB/LLM E2E and sustained performance remain `PENDING_SERVER`.


### 2026-12-06 — R0-09 offline source candidate PASS

Verified immutable candidate `04f050acd650de0c72b08549c91bcdefb5d6fd42`; all nine eligible CI workflows SUCCESS on the same SHA. [Offline release evidence](22_r0_09_offline_release_evidence.md). Stage10 full regression 868 PASS, 1 opt-in process E2E skip covered by dedicated successful step, 1 warning; actual isolated PostgreSQL, migration/schema check, V1/V2 process E2E, pinned clean CPU Restore PASS; Stage07 851 non-DB PASS/11 expected skips covered by dedicated DB/process steps, 25 campaign and 66 Provider PASS; Stage02 12 and benchmark 54 unittest PASS; Stage11 candidate image nonroot/networkless defaults PASS. Five audit tests PASS; 313 blob/path/mode versions, 22 recovery commits, zero findings in defined patterns (not full history or independent confidentiality proof); exact 56 IDs 40/16 mapping verified, all remain PENDING_SERVER. Two defense-in-depth Worker checks reject abstention with evidence and unsupported novelty score. No runtime dependency/schema/secret change. R0-09 PASS offline only; full R0 NOT PASS: R0-04-Q BLOCKED, R0-05/08 PARTIAL; rental NO_GO, Stage11 BLOCKED, Stage12 NOT_STARTED. No new resource approval; separately approved bounded synthetic feasibility amendment is a future decision, not inferred permission. Documentation-only closure follows verified code SHA; no new CI success claimed for that docs-only commit.


### D-023 — CONFIRMED: bounded technical feasibility exception (2026-12-06)

Owner explicitly approved the proposed separation of technical model feasibility from independent scientific acceptance, retaining two model candidates, both V1/V2 contracts, a maximum of 80 initial generation dispatches, and prior review of runtime, artifacts, compatibility and cost. This amends only the sequencing/rental rule in D-021/D-022: independent expert reference (R0-04-Q) and final expert quality thresholds no longer prevent a separately gated, synthetic-only A/B feasibility trial. Full R0 is NOT PASS, Stage11 BLOCKED, Stage12 NOT_STARTED. All 56 original real acceptance IDs and D-017/D-020 quality/security/destination requirements remain in force. No official grade, final model selection, product validation, or production acceptance from this trial.

This decision authorizes preparation, not spending, acquisition of paid resources, actual inference, production or secret changes. Before booking, complete the documentary and acquisition checks F0-01..06 and obtain explicit owner approval of the concrete host, all-inclusive cost ceiling/currency, reservation period and operator. After booking, F1/R1 actual isolation, image/artifact identity, driver, token budget, authenticated local endpoint and resource preflight must pass before any generation; only a separately authorized private campaign manifest may permit R0-07 execution. See `docs/deployment/13_d023_bounded_feasibility_preflight.md`. No automatic extension, retry, shared workload access or phase C/D. Proposed six-hour reservation, 48 GB-class GPU, 120s per criterion and <=160 min campaign expiry are planning ceilings, not a financial approval. Current status: D-023 CONFIRMED; FEASIBILITY_PREPARATION IN_PROGRESS; SERVER_RENTAL_NO_GO; LIVE_EXECUTION_NOT_AUTHORIZED.

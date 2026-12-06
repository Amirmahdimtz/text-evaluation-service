# Text Evaluation Service

Persian on-premise rubric-based text evaluation for `speech`, `media`, and `research`. The project uses FastAPI, an asynchronous PostgreSQL-backed job/Worker workflow, a configurable **internal** vLLM-compatible inference provider, source-grounded criterion evidence and deterministic Python scoring.

> **Engineering status (2026-12-06): R0-09 offline source candidate PASS; Stage 11 BLOCKED / Stage 12 NOT_STARTED / server rental NO_GO.** Explicit synthetic staging, two-process API/Worker + PostgreSQL and stub, clean CPU install/restore, and the bounded offline benchmark harness have passing same-SHA CI evidence (04f050a). Real model, organization-specific acceptance, production deployment and quality remain unverified. See [current recovery tracker](docs/requirements/08_pre_server_recovery_baseline.md).

## Source layout

- `src/host/`: HTTP/Worker entrypoints and fail-closed YAML settings.
- `src/application/text_evaluation/`: API controller and Pydantic DTOs.
- `src/core/services/text_evaluation/`: criteria, rubric, scoring, orchestration and Worker logic.
- `src/infrastructure/`: internal model provider, scoped PostgreSQL repositories, signed-identity and authenticated encryption.
- `tests/`: synthetic validation, contract, failure/recovery and isolated PostgreSQL integration.
- `scripts/verification/`: network-free default Stage 11 smoke/preflight scripts.

## GPU-free verification on an existing checkout

The following **does not start the API, Worker, database, vLLM, Docker or a GPU job**. Use the existing project `.venv` on Simorgh; do not run package installation or migrate a shared database as part of this check.

```bash
cd /srv/projects/text-evaluation-service
git pull --ff-only origin main
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests \
  --ignore=tests/test_stage05_postgres.py \
  --ignore=tests/test_stage06_rubric_postgres.py \
  --ignore=tests/test_stage09_postgres.py \
  --ignore=tests/test_stage10_postgres.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python \
  scripts/verification/stage11_persian_domain_smoke.py --domain speech
```

The final command's default result is `DRY_RUN_NO_NETWORK`, **not** a model-quality PASS. Do **not** add `--execute-approved` while vLLM is down or without a fresh resource-scoped permission.

## Installation and handoff

See [GPU-free setup and handoff instructions](docs/deployment/11_gpu_free_preparation_and_handoff.md) for Python installation on a **separate approved test machine**, the guarded isolated-DB procedure, actual API contract, known startup limitations and the bounded plan once GPU is available. See [Stage 11 product gap review](docs/verification/15_stage11_product_gap_review.md) and the [56-ID proposed responsibility matrix](docs/verification/14_stage11_product_handoff_scope_matrix.md).

**Important:** all checked-in inference, Worker and HTTP security flags remain disabled, with loopback-only binding. The legacy development DB is guarded, and R0-02 added an explicitly opted-in, owner-only synthetic staging profile with a separate loopback `tes_stage11_*` PostgreSQL database and runtime secret references. `Dockerfile.stage11-candidate` builds an API-only engineering image; the existing Compose file provisions only a dedicated test PostgreSQL, not a production stack. Running the API alone does not activate evaluation. Use the [clean Linux CPU install/restore runbook](docs/deployment/12_r0_06_clean_install_and_restore.md), not an old shared-host command or a Windows Docker restore drill.

The new [bounded campaign runner](docs/ai/06_r0_07_bounded_campaign_runbook.md) defaults to a no-network dry run: `python -m scripts.benchmark.run_r0_07_feasibility`. Live mode requires independent approval and verified artifacts/resources. No server acquisition or model execution authorized by this source release.

Never commit or paste real customer texts, model IDs, signed tokens, secret values, DB connection strings or internal infrastructure details into this public repository.

[Offline release evidence](docs/verification/22_r0_09_offline_release_evidence.md): all nine CI workflows passed on the pinned source SHA. Full R0 remains NOT PASS; no server or Production authorization.


### D-023 — CONFIRMED: bounded technical feasibility exception (2026-12-06)

Owner explicitly approved the proposed separation of technical model feasibility from independent scientific acceptance, retaining two model candidates, both V1/V2 contracts, a maximum of 80 initial generation dispatches, and prior review of runtime, artifacts, compatibility and cost. This amends only the sequencing/rental rule in D-021/D-022: independent expert reference (R0-04-Q) and final expert quality thresholds no longer prevent a separately gated, synthetic-only A/B feasibility trial. Full R0 is NOT PASS, Stage11 BLOCKED, Stage12 NOT_STARTED. All 56 original real acceptance IDs and D-017/D-020 quality/security/destination requirements remain in force. No official grade, final model selection, product validation, or production acceptance from this trial.

This decision authorizes preparation, not spending, acquisition of paid resources, actual inference, production or secret changes. Before booking, complete the documentary and acquisition checks F0-01..06 and obtain explicit owner approval of the concrete host, all-inclusive cost ceiling/currency, reservation period and operator. After booking, F1/R1 actual isolation, image/artifact identity, driver, token budget, authenticated local endpoint and resource preflight must pass before any generation; only a separately authorized private campaign manifest may permit R0-07 execution. See `docs/deployment/13_d023_bounded_feasibility_preflight.md`. No automatic extension, retry, shared workload access or phase C/D. Proposed six-hour reservation, 48 GB-class GPU, 120s per criterion and <=160 min campaign expiry are planning ceilings, not a financial approval. Current status: D-023 CONFIRMED; FEASIBILITY_PREPARATION IN_PROGRESS; SERVER_RENTAL_NO_GO; LIVE_EXECUTION_NOT_AUTHORIZED.

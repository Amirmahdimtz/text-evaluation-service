# R0-06 — Clean CPU installation and synthetic recovery drill

Status: implementation candidate; actual CI evidence pending. This runbook is for a **dedicated disposable Linux test environment with synthetic data only**, not a production or shared server. D-022 permits offline engineering, not rental/GPU/production operations.

## 1. Artifact preparation (approved public acquisition workstation)

Use a clean checkout pinned to the exact candidate commit; record `git rev-parse HEAD`, OS/architecture, Python 3.12 patch version, pip version and Docker/Compose versions. Existing `Dockerfile.stage11-candidate` is a nonroot fail-closed application image candidate, not an end-to-end stack; this drill uses supervised host Python API/Worker and a dedicated Docker PostgreSQL. Do not mix the two deployment modes.

```bash
python3.12 -m venv .venv-acquire
mkdir -p "$APPROVED_WHEELHOUSE"
.venv-acquire/bin/python -m pip download --only-binary=:all: --require-hashes --no-deps \\
  -r requirements-stage11-linux-x86_64-py312.lock -d "$APPROVED_WHEELHOUSE"
.venv-acquire/bin/python scripts/verification/build_r0_06_wheel_lock.py "$APPROVED_WHEELHOUSE" > "$APPROVED_LOCK_FILE"
cmp requirements-stage11-linux-x86_64-py312.lock "$APPROVED_LOCK_FILE"
```

The wheelhouse must be initially empty and match the destination Python/OS/architecture. Preserve the exact wheel bytes, generated lock and approval record together, verifying trusted origin, licenses, vulnerability review and integrity before transfer. The lock includes resolved transitive dependencies; generating it is **not** publisher attestation or proof of bit-reproducible dependency resolution from public indexes. Keep it outside the wheelhouse. Use authorized acquisition of PostgreSQL 17 image; record actual image ID/digest and preserve approved image archive for offline import. Do not download models on the destination. Model/runtime/tokenizer artifacts are R0-08/R1 pending.

## 2. Clean CPU-only install (approved isolated test host)

Transfer source, approved lock and exact wheelhouse via authorized channel. Set variables to the real approved paths; use a clean checkout and new venv. Verify lock/manifest against trusted approval record before installation.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --no-index --no-deps --require-hashes --find-links "$APPROVED_WHEELHOUSE" -r "$APPROVED_LOCK_FILE"
.venv/bin/python -m pip check
.venv/bin/python -m pip freeze --all
docker image inspect postgres:17 >/dev/null
docker compose version
.venv/bin/python scripts/verification/stage11_isolated_process_runner.py
```

Default command is a no-op. No runtime pip download, GPU or model request. Do not substitute an unverified mutable image tag for an approved digest; the runner uses the locally available postgres:17 tag with --pull never. The test image is an engineering fixture only; whole-image provenance/legal/OS CVE and destination no-egress remain pending.

## 3. Explicit disposable test drill (only with host owner approval)

```bash
.venv/bin/python scripts/verification/stage11_isolated_process_runner.py --execute-isolated --staging-restore
```

Refuses existing DB/private profile settings, creates a uniquely named Compose project and new `tes_stage11_*` DB with random test credentials and a loopback port. The test generates owner-only temporary YAML and ephemeral RSA/AES and stub credentials, validates the configuration, runs explicit staging Alembic upgrade and schema check, then launches API and Worker with authenticated loopback Stub V2. Signed API request, six criteria, encrypted source/result, provisional score, cross-tenant negatives and prompt provenance are checked. Stops API/Worker, dumps the dedicated database to a 0600 temporary custom-format archive, checks digest, restores into a **new** uniquely named DB in the same dedicated container using transaction/exit-on-error; no --clean/drop. Starts API against restored DB with same keys, checks migration/schema, encrypted data and report equality, cross-tenant denial, then wrong synthetic AES key denial. No new inference on restore. Stops the test container; named volume retained, no destructive cleanup. An archive is temporary synthetic data only, not a retained production backup. Failed stop is a failed run.

## 4. Operational recovery boundary

For actual authorized staging/production: quiesce writers when required by recovery policy; take consistent database snapshot, encrypted backup with authenticated manifest, separately protected versioned key material (never key in archive), retained app/schema/rubric/artifact revisions and custody record. Restore to a new isolated DB, verify manifest and migrations, retrieve the appropriate historical key via authorized secret store, verify authorized reads and wrong-key denial, rehearse worker fencing/queue recovery and reconcile pending jobs before traffic. Do not point existing worker at restored pending jobs until policy/approval is established. Use rollback to prior validated release or forward-fix; never downgrade schema destructively. Require independent restore target and signed operator evidence. Record actual measured RPO/RTO, key rotation, encryption-at-rest and no-egress separately under R5; this drill is not that acceptance.

No confidential data, real model, GPU, actual organizational backup, server purchase or production authorization. CI and R0 tracker determine offline gate status; real platform tests remain PENDING_SERVER.

## 5. Frozen engineering artifact identity (first successful drill)

CI [47649881461](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47649881461), job 146083238547, on d7ccc9ae: Python 3.12.16 Linux x86_64, 36 distributions with exact wheel SHA-256 captured in `requirements-stage11-linux-x86_64-py312.lock`, pip check PASS, 21 focused tests PASS, actual staging Restore PASS and container stopped. The captured lock is platform-specific and intentionally separate from portable Windows/development requirements; do not install it on other architectures. The next CI verifies reacquisition against these fixed hashes and uses the observed PostgreSQL manifest digest `postgres@sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9`. On an approved isolated acquisition/CI host only, pull by digest and tag locally as postgres:17 for the existing Compose file; do not retag an existing shared server image. Staging restore refuses an absent/mismatched RepoDigest before creating resources. An archive-based offline import that lacks registry RepoDigest metadata must be separately verified against its approved image manifest/ID before defining another import path; do not bypass the guard. Hashes prove exact acquired bytes, not publisher/legal/OS security approval. No wheel bytes or backup contents are committed. Destination runtime/model artifact import remains pending.

Restore mode is deliberately Linux-only and requires the local default Docker socket (`unix:///var/run/docker.sock`); remote Docker context/DOCKER_HOST overrides are rejected before creating any resources. Do not run this Linux-only integration runner directly from Windows PowerShell. Use a separately authorized Linux test environment.


### 2026-12-06 — R0-06 PASS (clean CPU synthetic install and restore)

Final verified commit `58cc8cd464b6e0a2bb353bbf7b67bdaff6de1872`, [CI 47650322304](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47650322304), all three jobs SUCCESS. Clean install of 36 exact Linux x86_64/Python 3.12.16 wheel hashes, pip check PASS, 25 focused safety tests PASS; actual dedicated PostgreSQL staging migration, real supervised API/Worker, authenticated V2 stub, backup and restore into new DB, schema check, encrypted report equality, wrong-key and tenant negatives, no GPU requests, container stopped/volume retained. PostgreSQL pinned manifest digest sha256:97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9, observed image ID sha256:27aa017e1766f3ab3af3701c15f045b222603c679d06876caadc9d24f6093ade. Existing staging and development process E2E and full regression 841 PASS, 1 opt-in skip covered by dedicated test, 1 warning; Stage03 54 and Stage02 12 unittest PASS, OSV no known vulnerabilities in scanned Python scope. First clean run 47649881461 PASS; replay 47650098148 failed at lock file comparison due to JS ordering of package names sharing prefixes (wheel hashes unchanged), corrected at fb6eed1 and replay 47650187929 PASS; final local Linux Docker guard tested in 47650322304. No model/GPU, confidential data, production or destination operations. Temporary synthetic archive is not a production encrypted backup; real platform provenance/legal/OS scans, model artifact, operational no-egress, key custody and RPO/RTO remain PENDING_SERVER/ORGANIZATION. R0-06 engineering gate PASS, R0-07 source review started; executable bounded campaign not yet implemented. Full R0 not PASS (R0-04-Q BLOCKED, R0-05 PARTIAL), Stage11 BLOCKED, Stage12 NOT_STARTED, rental NO_GO.

"""Bounded public-synthetic Phase A/B feasibility, one model/contract slot per run.

Default is a read-only plan. Live use requires separately approved private
campaign manifest, local endpoint, and explicit opt-in. No model lifecycle,
external access, database, retry, or official score.
"""
from __future__ import annotations

import argparse
import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
from uuid import uuid4

from src.core.services.text_evaluation.criterion_evaluation_service import CriterionEvaluationService
from src.core.services.text_evaluation.rubric_schema import RubricSnapshot
from src.infrastructure.providers.llm.local_llm_provider import LocalLlmProvider, LlmProviderError
from src.infrastructure.providers.llm.structured_response import OFFSET_CONTRACT_V1, QUOTE_CONTRACT_V2
from src.infrastructure.security.secrets import SecretResolver
from src.infrastructure.utils.config_reader import ConfigReader
from scripts.benchmark.validate_stage03_outputs import strict_json_loads, validate_record
from scripts.verification.stage11_vllm_diagnostics import _response_metadata

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "scripts/benchmark/fixtures/r0_04_synthetic_development_v1.json"
RUBRICS = ROOT / "tests/fixtures/stage06_candidate_rubrics.json"
SELECTED = (("SP-01", "speech", "speech_clarity"),
            ("ME-01", "media", "media_message_clarity"),
            ("RE-01", "research", "research_academic_writing"))
SLOTS = {f"{index}-{name}": (index - 1, contract)
         for index in (1, 2)
         for name, contract in (("v1", OFFSET_CONTRACT_V1), ("v2", QUOTE_CONTRACT_V2))}
SAFE_ERRORS = frozenset({
    "LLM_NOT_CONFIGURED", "LLM_CONFIG_INVALID", "LLM_CONFIG_INCOMPLETE",
    "LLM_ENDPOINT_DENIED", "LLM_MODEL_UNAVAILABLE", "LLM_HTTP_REJECTED",
    "LLM_TRANSIENT_HTTP", "LLM_RETRY_EXHAUSTED", "LLM_CIRCUIT_OPEN",
    "LLM_ADMISSION_TIMEOUT", "LLM_SCHEMA_REJECTED", "LLM_INVALID_RESPONSE",
    "LLM_RESPONSE_TOO_LARGE", "LLM_INCOMPLETE_GENERATION",
    "LLM_INPUT_REJECTED", "LLM_PROVIDER_CLOSED", "LLM_REDIRECT_DENIED",
    "LLM_CREDENTIAL_UNAVAILABLE",
})
SAFE_KINDS = frozenset({"REQUEST_TIMEOUT", "TRANSPORT_ERROR", "HTTP_429", "HTTP_500",
                        "HTTP_502", "HTTP_503", "HTTP_504"})
SHA = re.compile(r"[a-f0-9]{64}")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")


@dataclass(frozen=True)
class Task:
    phase: str
    case_id: str
    domain: str
    source: str
    rubric: RubricSnapshot
    criterion: object

    @property
    def code(self):
        return self.criterion.criterion_code

    @property
    def needs_model(self):
        return self.code != "research_novelty"

    def metadata(self):
        return {"phase": self.phase, "case_id": self.case_id, "domain": self.domain,
                "criterion_code": self.code, "needs_model": self.needs_model,
                "source_sha256": hashlib.sha256(self.source.encode("utf-8")).hexdigest(),
                "rubric_sha256": self.rubric.fingerprint()}


def load_tasks() -> tuple[Task, ...]:
    data = strict_json_loads(FIXTURE.read_bytes())
    if (data["dataset_id"], data["dataset_version"], data["source_classification"],
            data["split"], data["expert_labels_revision"]) != (
            "r0-04-public-synthetic-development", "v1", "synthetic", "development", None):
        raise ValueError("CAMPAIGN_FIXTURE_INVALID")
    cases = {c["case_id"]: c for c in data["cases"]}
    snapshots = strict_json_loads(RUBRICS.read_bytes())
    first, second = [], []
    for case_id, domain, code in SELECTED:
        case = cases[case_id]
        source = case["original_text"]
        rubric = RubricSnapshot.model_validate(snapshots[domain])
        if (case["domain"] != domain or rubric.evaluation_type != domain
                or rubric.version != "candidate-0.1" or not 32 <= len(source) <= 2048
                or set(case["target_criteria"]) != {c.criterion_code for c in rubric.criteria}):
            raise ValueError("CAMPAIGN_FIXTURE_INVALID")
        matches = [c for c in rubric.criteria if c.criterion_code == code]
        if len(matches) != 1:
            raise ValueError("CAMPAIGN_CRITERION_INVALID")
        first.append(Task("A", case_id, domain, source, rubric, matches[0]))
        second.extend(Task("B", case_id, domain, source, rubric, c) for c in rubric.criteria)
    tasks = tuple(first + second)
    if len(first) != 3 or len(second) != 18 or sum(t.needs_model for t in tasks) != 20:
        raise ValueError("CAMPAIGN_BUDGET_INVALID")
    return tasks


def plan() -> dict:
    tasks = load_tasks()
    return {"status": "DRY_RUN_NO_NETWORK_NO_GPU", "policy": "R0-07-AB-v1",
            "slots": list(SLOTS), "max_generation_dispatches": 80,
            "max_dispatches_per_slot": 20, "max_seconds_per_criterion": 120,
            "phase_A": 3, "phase_B": 17, "phase_B_final_records": 18,
            "fixture_sha256": hashlib.sha256(FIXTURE.read_bytes()).hexdigest(),
            "rubrics_sha256": hashlib.sha256(RUBRICS.read_bytes()).hexdigest(),
            "tasks": [t.metadata() for t in tasks], "actual_model_requests": 0,
            "expert_accuracy": "NOT_MEASURABLE"}


def _hash(value: object) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")).encode("utf-8")).hexdigest()


def _utc(value: str) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        raise ValueError("CAMPAIGN_TIME_INVALID")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def validate_manifest(data: dict, *, now: datetime) -> dict:
    fields = {"approval_id", "expires_utc", "source_commit", "fixture_sha256", "rubrics_sha256",
              "port", "timeout_seconds", "max_context_tokens", "max_output_tokens",
              "thinking_mode", "models", "operator_attests_isolation_and_artifacts"}
    if type(data) is not dict or set(data) != fields:
        raise ValueError("CAMPAIGN_MANIFEST_INVALID")
    expected = plan()
    if (not IDENTIFIER.fullmatch(data["approval_id"])
            or not re.fullmatch(r"[a-f0-9]{40}", data["source_commit"])
            or data["fixture_sha256"] != expected["fixture_sha256"]
            or data["rubrics_sha256"] != expected["rubrics_sha256"]
            or data["operator_attests_isolation_and_artifacts"] is not True
            or not 0 < (_utc(data["expires_utc"]) - now).total_seconds() <= 9600
            or type(data["port"]) is not int or not 1024 <= data["port"] <= 65535
            or type(data["timeout_seconds"]) is not int or not 1 <= data["timeout_seconds"] <= 120
            or type(data["max_context_tokens"]) is not int or not 2048 <= data["max_context_tokens"] <= 32768
            or type(data["max_output_tokens"]) is not int or not 128 <= data["max_output_tokens"] <= 2048
            or data["max_output_tokens"] >= data["max_context_tokens"]
            or data["thinking_mode"] not in ("runtime_default", "disabled")
            or type(data["models"]) is not list or len(data["models"]) != 2):
        raise ValueError("CAMPAIGN_MANIFEST_INVALID")
    for model in data["models"]:
        if (type(model) is not dict or set(model) != {"api_id", "revision", "artifact_sha256",
                                                    "tokenizer_sha256", "runtime_sha256"}
                or not IDENTIFIER.fullmatch(model["api_id"])
                or not IDENTIFIER.fullmatch(model["revision"])
                or not all(SHA.fullmatch(model[field]) for field in
                           ("artifact_sha256", "tokenizer_sha256", "runtime_sha256"))):
            raise ValueError("CAMPAIGN_MODEL_INVALID")
    if (len({m["artifact_sha256"] for m in data["models"]}) != 2
            or len({m["api_id"] for m in data["models"]}) != 2):
        raise ValueError("CAMPAIGN_MODELS_NOT_DISTINCT")
    return data


def _safe_error(exc: Exception) -> dict:
    if isinstance(exc, TimeoutError):
        return {"error_code": "CRITERION_WALL_TIMEOUT", "failure_kind": "REQUEST_TIMEOUT"}
    code = str(exc) if isinstance(exc, LlmProviderError) else ""
    kind = exc.failure_kind if isinstance(exc, LlmProviderError) else None
    return {"error_code": code if code in SAFE_ERRORS else "CAMPAIGN_EXECUTION_FAILED",
            "failure_kind": kind if kind in SAFE_KINDS else "UNAVAILABLE"}


class ObservedProvider(LocalLlmProvider):
    """Reuse the actual provider; observe only bounded dispatch metadata."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.dispatches = 0
        self.observation = None

    async def _send(self, method, path, payload=None):
        if method != "POST" or path != "/chat/completions":
            return await super()._send(method, path, payload)
        if self.dispatches >= 20 or self._config.max_attempts != 1:
            raise ValueError("CAMPAIGN_DISPATCH_BUDGET")
        self.dispatches += 1
        self.observation = {"request_sha256": _hash(payload),
                            "schema_sha256": _hash(payload["response_format"]["json_schema"]["schema"]),
                            "finish_reason": "UNAVAILABLE", "reported_usage": None,
                            "json_syntax": "UNAVAILABLE"}
        started = time.monotonic()
        try:
            result = await super()._send(method, path, payload)
            self.observation.update(_response_metadata(result))
            self.observation["model_identity_match"] = result.get("model") == self._config.model_id
            return result
        finally:
            self.observation["dispatch_wall_ms"] = round((time.monotonic() - started) * 1000)


def _provider(data, slot, *, transport=None):
    index, contract = SLOTS[slot]
    model = data["models"][index]
    config = ConfigReader()
    if config.environment != "development" or not config.settings.security.deny_external_egress:
        raise ValueError("CAMPAIGN_ENVIRONMENT_INVALID")
    llm = type(config.settings.llm).model_validate({
        "enabled": True, "endpoint": f"http://127.0.0.1:{data['port']}/v1",
        "model_id": model["api_id"], "model_revision": model["revision"],
        "credential_ref": "env://TES_R0_07_MODEL_TOKEN", "max_input_characters": 2048,
        "max_context_tokens": data["max_context_tokens"], "max_output_tokens": data["max_output_tokens"],
        "timeout_seconds": data["timeout_seconds"], "max_concurrency": 1, "max_attempts": 1,
        "retry_backoff_seconds": 0, "circuit_failures": 1, "circuit_reset_seconds": 10,
        "temperature": 0, "thinking_mode": data["thinking_mode"], "contract_version": contract,
    })
    config.settings = config.settings.model_copy(update={"llm": llm})
    return ObservedProvider(config, SecretResolver(), transport=transport)


def _latency(values):
    ordered = sorted(values)
    return {"n": len(ordered), "p50_ms": ordered[math.ceil(len(ordered)*.5)-1] if ordered else None,
            "p95_ms": ordered[math.ceil(len(ordered)*.95)-1] if ordered else None}


async def run_slot_async(provider, *, run_id, seconds, deadline, emit):
    """A then B; every started attempt and all unstarted tasks are accounted for."""
    tasks = load_tasks()
    service = CriterionEvaluationService(provider)
    rows = []
    halted = False
    fatal = False
    for task in tasks:
        row = task.metadata()
        if halted or time.monotonic() >= deadline:
            if not halted:
                fatal = True
                halted = True
            row.update(status="NOT_RUN", dispatches=0)
        else:
            before = provider.dispatches
            provider.observation = None
            started = time.monotonic()
            emit({**row, "event": "CRITERION_STARTED", "run_id": run_id})
            try:
                remaining = min(seconds, deadline - time.monotonic())
                if remaining <= 0:
                    raise TimeoutError
                async with asyncio.timeout(remaining):
                    result = await service.evaluate_criterion_async(
                        criterion=task.criterion, original_text=task.source,
                        rubric_checksum=task.rubric.fingerprint())
                final = {"criterion_code": result.criterion_code, "status": result.status,
                         "score": result.score, "reason": result.reason,
                         "strengths": list(result.strengths), "weaknesses": list(result.weaknesses),
                         "recommendations": list(result.recommendations),
                         "evidence": [{"source_kind": "original_submission", "quote": q,
                                       "start_offset": a, "end_offset": b} for q, a, b in result.evidence]}
                if (validate_record({"run_id": run_id, "attempt_id": "1", "case_id": task.case_id,
                                     "model_id": "declared-local-candidate", "domain": task.domain,
                                     "rubric_version": task.rubric.version, "original_text": task.source,
                                     "output": final})
                        or result.reason_code == "EVIDENCE_UNVERIFIABLE"
                        or provider.dispatches - before != int(task.needs_model)
                        or (not task.needs_model and result.status != "not_assessed")):
                    raise ValueError("CAMPAIGN_FINAL_RECORD_INVALID")
                row.update(status="VALID", assessment_status=result.status,
                           score=result.score, evidence_count=len(result.evidence))
            except Exception as exc:
                row.update(status="FAILED", **_safe_error(exc))
                halted = True
                # Only a plain schema rejection/incomplete output eliminates
                # this slot without globally blocking subsequent operator slots.
                fatal = (row["error_code"] not in {"LLM_SCHEMA_REJECTED", "LLM_INCOMPLETE_GENERATION"}
                         or (provider.observation or {}).get("model_identity_match") is False)
            row.update(wall_ms=round((time.monotonic()-started)*1000),
                       dispatches=provider.dispatches-before,
                       observation=provider.observation)
        rows.append(row)
        emit({**row, "event": "CRITERION_RESULT", "run_id": run_id})
    passed = all(row["status"] == "VALID" for row in rows)
    return {"status": "SLOT_FEASIBILITY_PASS" if passed else "SLOT_FEASIBILITY_FAIL",
            "run_id": run_id, "prompt_version": service.prompt_version,
            "planned_generation_dispatches": 20, "generation_dispatches": provider.dispatches,
            "dispatch_semantics": "CLIENT_DISPATCH_UPPER_BOUND_NOT_SERVER_RECEIPT",
            "valid_generation_criteria": sum(r["status"] == "VALID" and r["needs_model"] for r in rows),
            "phase_A_valid": sum(r["status"] == "VALID" and r["phase"] == "A" for r in rows),
            "phase_B_valid": sum(r["status"] == "VALID" and r["phase"] == "B" for r in rows),
            "failed": sum(r["status"] == "FAILED" for r in rows),
            "not_run": sum(r["status"] == "NOT_RUN" for r in rows),
            "valid_criterion_wall": _latency([r["wall_ms"] for r in rows if r["status"] == "VALID" and r["needs_model"]]),
            "failed_criterion_wall": _latency([r["wall_ms"] for r in rows if r["status"] == "FAILED"]),
            "global_halt": fatal, "expert_accuracy": "NOT_MEASURABLE",
            "server_phase_timings": "UNAVAILABLE", "official_score": False}


def _private_directory(path: Path) -> Path:
    if sys.platform != "linux" or not path.is_absolute() or path.resolve(strict=True) != path:
        raise ValueError("CAMPAIGN_DIRECTORY_INVALID")
    st = path.stat()
    if (not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077
            or path == ROOT or ROOT in path.parents):
        raise ValueError("CAMPAIGN_DIRECTORY_INVALID")
    return path


def _private_read(path: Path) -> bytes:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        st = os.fstat(stream.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077 or st.st_size > 65536:
            raise ValueError("CAMPAIGN_FILE_INVALID")
        return stream.read(65537)


def _create(path: Path):
    return os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600),
                     "w", encoding="utf-8")


def _sync_directory(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _receipt(path: Path, content: str) -> None:
    """Persist marker and directory entry before allowing another slot."""
    with _create(path) as stream:
        stream.write(content + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    _sync_directory(path.parent)


def _gpu_snapshot():
    # Aggregate device readings only, not process attribution or peak VRAM.
    try:
        result = subprocess.run(["nvidia-smi", "--query-gpu=memory.total,memory.used,utilization.gpu",
                                 "--format=csv,noheader,nounits"], capture_output=True, text=True,
                                check=True, timeout=5)
        rows = []
        for line in result.stdout.splitlines():
            match = re.fullmatch(r"\s*(\d+),\s*(\d+),\s*(\d+)\s*", line)
            if not match or len(rows) >= 16:
                return None
            total, used, util = map(int, match.groups())
            if not 0 <= used <= total <= 10_000_000 or not 0 <= util <= 100:
                return None
            rows.append({"total_mib": total, "used_mib": used, "utilization_percent": util})
        return rows or None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def _require_live_environment(data):
    forbidden = ("TES_STAGE05_DATABASE_URL", "TES_STAGE11_SETTINGS_FILE", "TES_STAGE11_PROCESS_E2E",
                 "TES_STAGE11_STAGING_SETTINGS_FILE", "TES_STAGE11_STAGING_DATABASE_URL")
    if (os.getenv("TES_ENVIRONMENT", "development") != "development"
            or any(os.environ.get(key) for key in forbidden)):
        raise ValueError("CAMPAIGN_ENVIRONMENT_INVALID")
    token = SecretResolver().resolve_reference("env://TES_R0_07_MODEL_TOKEN")
    if not token or any(ord(c) < 33 or ord(c) > 126 for c in token):
        raise ValueError("CAMPAIGN_TOKEN_INVALID")
    # Check actual checkout without fetching, including tracked/untracked edits.
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, check=True,
                              capture_output=True, text=True, timeout=10).stdout.strip()
    if git("rev-parse", "HEAD") != data["source_commit"] or git("status", "--porcelain"):
        raise ValueError("CAMPAIGN_CHECKOUT_INVALID")


async def _live_slot(data, slot, emit, run_id, deadline):
    provider = _provider(data, slot)
    try:
        # Metadata GET is separate from the generation budget; identity alone
        # cannot establish the artifact SHA/revision.
        async with asyncio.timeout(min(data["timeout_seconds"], deadline-time.monotonic())):
            await provider.model_metadata_async()
        return await run_slot_async(provider, run_id=run_id, seconds=data["timeout_seconds"],
                                    deadline=deadline, emit=emit)
    finally:
        await provider.aclose()


def execute(directory: Path, slot: str) -> dict:
    import fcntl  # Linux only; no import in default dry-run.
    directory = _private_directory(directory)
    data = validate_manifest(strict_json_loads(_private_read(directory / "approval.json")),
                             now=datetime.now(timezone.utc))
    _require_live_environment(data)
    fingerprint = _hash(data)
    lock_fd = os.open(directory / "campaign.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(lock_fd, "rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        binding = directory / "manifest.sha256"
        if binding.exists():
            if _private_read(binding).decode("ascii").strip() != fingerprint:
                raise ValueError("CAMPAIGN_CHANGED")
        else:
            _receipt(binding, fingerprint)
        if (directory / "HALTED").exists():
            raise ValueError("CAMPAIGN_HALTED")
        # A claim without a terminal receipt is an interrupted run: no replay
        # and no further slots until a new explicit operator campaign decision.
        for other in SLOTS:
            if (directory / (other + ".jsonl")).exists() and not (directory / (other + ".done")).exists():
                raise ValueError("CAMPAIGN_INTERRUPTED")
        run_id = uuid4().hex
        with _create(directory / (slot + ".jsonl")) as journal:
            def emit(row):
                journal.write(json.dumps(row, ensure_ascii=True, sort_keys=True) + "\n")
                journal.flush()
                os.fsync(journal.fileno())
            emit({"event": "RUN_STARTED", "run_id": run_id, "slot": slot,
                  "manifest_sha256": fingerprint, "source_commit": data["source_commit"],
                  "model": data["models"][SLOTS[slot][0]], "contract": SLOTS[slot][1],
                  "artifact_identity": "OPERATOR_ATTESTED_NOT_INDEPENDENTLY_VERIFIED",
                  "timeout_seconds": data["timeout_seconds"], "max_context_tokens": data["max_context_tokens"],
                  "max_output_tokens": data["max_output_tokens"], "thinking_mode": data["thinking_mode"]})
            # Persist the new slot directory entry before any model dispatch.
            # A host crash must leave an interrupted claim, never a free slot.
            _sync_directory(directory)
            deadline = time.monotonic() + (_utc(data["expires_utc"]) - datetime.now(timezone.utc)).total_seconds()
            gpu_before = _gpu_snapshot()
            try:
                if gpu_before is None or time.monotonic() >= deadline:
                    raise ValueError("CAMPAIGN_GPU_OR_DEADLINE_UNAVAILABLE")
                result = asyncio.run(_live_slot(data, slot, emit, run_id, deadline))
            except Exception as exc:
                # No successful receipt or more slots after a preflight/unknown failure.
                result = {"status": "SLOT_ABORTED", "run_id": run_id, "global_halt": True,
                          **_safe_error(exc)}
            result["gpu_before"] = gpu_before
            result["gpu_after"] = _gpu_snapshot()
            result["gpu_measurement"] = "DEVICE_SNAPSHOTS_NOT_PEAK_OR_REQUEST_ATTRIBUTION"
            if result["gpu_after"] is None:
                result["global_halt"] = True
                result["status"] = "SLOT_ABORTED"
            emit({"event": "RUN_FINISHED", **result})
            if result["global_halt"]:
                _receipt(directory / "HALTED", run_id)
            _receipt(directory / (slot + ".done"), run_id)
            return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-approved", action="store_true")
    parser.add_argument("--campaign-dir", type=Path)
    parser.add_argument("--slot", choices=tuple(SLOTS))
    args = parser.parse_args(argv)
    if not args.execute_approved:
        if args.campaign_dir or args.slot:
            parser.error("Live options require --execute-approved")
        print(json.dumps(plan(), sort_keys=True))
        return 0
    if args.campaign_dir is None or args.slot is None:
        parser.error("Live execution requires private campaign directory and slot")
    try:
        result = execute(args.campaign_dir, args.slot)
    except Exception:
        print(json.dumps({"status": "CAMPAIGN_REFUSED_OR_INTERRUPTED"}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "SLOT_FEASIBILITY_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

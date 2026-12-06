"""No real network, GPU, database or credentials in campaign tests."""
import asyncio
from datetime import datetime, timedelta, timezone
import json
import time

import httpx
import pytest

from scripts.benchmark import run_r0_07_feasibility as runner


@pytest.fixture
def manifest(monkeypatch):
    for key in ("TES_STAGE05_DATABASE_URL", "TES_STAGE11_SETTINGS_FILE",
                "TES_STAGE11_STAGING_SETTINGS_FILE", "TES_STAGE11_STAGING_DATABASE_URL"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("TES_ENVIRONMENT", "development")
    monkeypatch.setenv("TES_R0_07_MODEL_TOKEN", "synthetic-mock-token")
    p = runner.plan()
    return {"approval_id": "synthetic-test", "expires_utc":
            (datetime.now(timezone.utc)+timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "source_commit": "a"*40, "fixture_sha256": p["fixture_sha256"],
            "rubrics_sha256": p["rubrics_sha256"], "port": 18090, "timeout_seconds": 2,
            "max_context_tokens": 8192, "max_output_tokens": 512, "thinking_mode": "runtime_default",
            "operator_attests_isolation_and_artifacts": True,
            "models": [{"api_id": "synthetic-"+str(i), "revision": "stub-v1",
                        "artifact_sha256": str(i)*64, "tokenizer_sha256": "b"*64,
                        "runtime_sha256": "c"*64} for i in (1, 2)]}


def test_dry_run_never_executes(monkeypatch, capsys):
    monkeypatch.setattr(runner, "execute", lambda *a: pytest.fail("live"))
    monkeypatch.setattr(runner, "_gpu_snapshot", lambda: pytest.fail("GPU"))
    assert runner.main([]) == 0
    p = json.loads(capsys.readouterr().out)
    assert p["max_generation_dispatches"] == 80
    assert p["actual_model_requests"] == 0
    assert len(p["tasks"]) == 21
    assert sum(t["needs_model"] for t in p["tasks"]) == 20
    assert "original_text" not in json.dumps(p)


@pytest.mark.parametrize("change", [
    {"timeout_seconds": 121}, {"port": 80}, {"operator_attests_isolation_and_artifacts": False},
    {"fixture_sha256": "d"*64}, {"expires_utc": "2020-01-01T00:00:00Z"},
    {"thinking_mode": "unknown"}, {"max_output_tokens": True},
])
def test_manifest_invalid(manifest, change):
    with pytest.raises(ValueError):
        runner.validate_manifest(manifest | change, now=datetime.now(timezone.utc))


def test_manifest_accepts_two_distinct_candidates(manifest):
    assert runner.validate_manifest(manifest, now=datetime.now(timezone.utc)) == manifest
    manifest["models"][1] = manifest["models"][0]
    with pytest.raises(ValueError):
        runner.validate_manifest(manifest, now=datetime.now(timezone.utc))


def simulate(manifest, slot, fail_at=None, failure="schema", deadline=30):
    calls, events = [], []
    def handler(req):
        calls.append(req)
        assert req.url.host == "127.0.0.1"
        assert req.headers["authorization"] == "Bearer synthetic-mock-token"
        body = json.loads(req.content)
        user = body["messages"][1]["content"]
        source = user.rsplit("\n<source>\n", 1)[1].rsplit("\n</source>", 1)[0]
        code = user.split("\nCriterion: ", 1)[1].split("\n", 1)[0]
        if len(calls) == fail_at and failure == "http":
            return httpx.Response(503, text="PRIVATE_MARKER")
        quote = source[:12]
        evidence = [quote] if slot.endswith("v2") else [
            {"source_kind": "original_submission", "quote": quote,
             "start_offset": 0, "end_offset": len(quote)}]
        payload = {"criterion_code": code, "status": "assessed", "score": 4,
                   "reason": "PRIVATE_MARKER", "strengths": [], "weaknesses": [],
                   "recommendations": [], "evidence": evidence}
        if len(calls) == fail_at:
            payload["score"] = 99
        return httpx.Response(200, json={"model": body["model"],
            "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(payload)}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120}})
    async def run():
        provider = runner._provider(manifest, slot, transport=httpx.MockTransport(handler))
        try:
            return await runner.run_slot_async(provider, run_id="stub", seconds=2,
                deadline=time.monotonic()+deadline, emit=events.append)
        finally:
            await provider.aclose()
    result = asyncio.run(run())
    assert "PRIVATE_MARKER" not in json.dumps(events)
    assert "synthetic-mock-token" not in json.dumps(events)
    return result, calls, events


@pytest.mark.parametrize("slot", ["1-v1", "1-v2", "2-v1", "2-v2"])
def test_full_slot_all_four_combinations(manifest, slot):
    result, calls, events = simulate(manifest, slot)
    assert result["status"] == "SLOT_FEASIBILITY_PASS"
    assert result["phase_A_valid"] == 3 and result["phase_B_valid"] == 18
    assert len(calls) == result["generation_dispatches"] == 20
    assert result["valid_generation_criteria"] == 20
    novelty = [r for r in events if r.get("event") == "CRITERION_RESULT"
               and r["criterion_code"] == "research_novelty"]
    assert novelty[0]["dispatches"] == 0 and novelty[0]["assessment_status"] == "not_assessed"


@pytest.mark.parametrize("fail_at,kind,halt", [(2,"schema",False),(5,"schema",False),(2,"http",True)])
def test_stop_after_first_failure_no_retry(manifest, fail_at, kind, halt):
    result, calls, events = simulate(manifest, "1-v2", fail_at, kind)
    assert len(calls) == fail_at
    assert result["status"] == "SLOT_FEASIBILITY_FAIL" and result["global_halt"] is halt
    assert result["failed"] == 1
    assert result["not_run"] == 21-fail_at
    assert sum(r.get("event") == "CRITERION_RESULT" for r in events) == 21


def test_deadline_before_dispatch(manifest):
    result, calls, events = simulate(manifest, "1-v1", deadline=-1)
    assert not calls and result["not_run"] == 21 and result["global_halt"]


def test_whole_criterion_timeout(manifest):
    async def handler(req):
        await asyncio.sleep(.2)
        pytest.fail("timeout did not cancel")
    async def run():
        provider = runner._provider(manifest, "1-v1", transport=httpx.MockTransport(handler))
        try:
            return await runner.run_slot_async(provider, run_id="stub", seconds=.01,
                deadline=time.monotonic()+5, emit=lambda row: None)
        finally:
            await provider.aclose()
    result = asyncio.run(run())
    assert result["failed"] == 1 and result["not_run"] == 20
    assert result["global_halt"] and result["generation_dispatches"] == 1

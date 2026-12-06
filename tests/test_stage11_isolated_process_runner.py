"""Offline-only controls for the opt-in Stage11 isolated process runner."""
import json
import os

import pytest

from scripts.verification import stage11_isolated_process_runner as runner


def test_default_is_noop(monkeypatch, capsys):
    monkeypatch.setattr(
        runner, "execute_isolated",
        lambda: pytest.fail("dry run must never call Docker"),
    )
    assert runner.main([]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == (
        "DRY_RUN_NO_DOCKER_NO_NETWORK"
    )


@pytest.mark.parametrize("name", [
    "TES_STAGE05_DATABASE_URL",
    "TES_STAGE11_SETTINGS_FILE",
    "TES_STAGE11_DB_PASSWORD",
    "TES_STAGE11_DB_PORT",
    "TES_STAGE11_STAGING_SETTINGS_FILE",
    "TES_STAGE11_STAGING_DATABASE_URL",
])
def test_existing_db_or_private_runtime_rejected(monkeypatch, name):
    for key in (
        "TES_STAGE05_DATABASE_URL", "TES_STAGE11_SETTINGS_FILE",
        "TES_STAGE11_DB_PASSWORD", "TES_STAGE11_DB_PORT",
        "TES_STAGE11_STAGING_SETTINGS_FILE", "TES_STAGE11_STAGING_DATABASE_URL",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("TES_ENVIRONMENT", "development")
    monkeypatch.setenv(name, "synthetic-occupied-test-scope")
    with pytest.raises(RuntimeError, match="STAGE11_EXISTING_ENVIRONMENT_REFUSED"):
        runner.execute_isolated()


def test_non_dev_runner_rejected_before_docker(monkeypatch):
    for key in (
        "TES_STAGE05_DATABASE_URL", "TES_STAGE11_SETTINGS_FILE",
        "TES_STAGE11_DB_PASSWORD", "TES_STAGE11_DB_PORT",
        "TES_STAGE11_STAGING_SETTINGS_FILE", "TES_STAGE11_STAGING_DATABASE_URL",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("TES_ENVIRONMENT", "staging")
    with pytest.raises(RuntimeError, match="STAGE11_EXISTING_ENVIRONMENT_REFUSED"):
        runner.execute_isolated()


def test_image_absent_or_docker_error_fails_closed_without_leak(
    monkeypatch, capsys,
):
    for key in (
        "TES_STAGE05_DATABASE_URL", "TES_STAGE11_SETTINGS_FILE",
        "TES_STAGE11_DB_PASSWORD", "TES_STAGE11_DB_PORT",
        "TES_STAGE11_STAGING_SETTINGS_FILE", "TES_STAGE11_STAGING_DATABASE_URL",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("TES_ENVIRONMENT", "development")

    def docker_unavailable(*args, **kwargs):
        raise FileNotFoundError("synthetic-sensitive-error-message")

    monkeypatch.setattr(runner, "_invoke", docker_unavailable)
    assert runner.main(["--execute-isolated"]) == 2
    output = capsys.readouterr().out
    assert "synthetic-sensitive-error-message" not in output
    assert "STAGE11_ISOLATED_RUN_ABORTED" in output

@pytest.mark.parametrize("failure_phase", [
    "compose_up", "postgres_readiness", "schema_migration", "api_worker_e2e",
])
def test_failure_phase_redacted_and_unique_container_stop_attempted(
    monkeypatch, capsys, failure_phase
):
    for key in (
        "TES_STAGE05_DATABASE_URL", "TES_STAGE11_SETTINGS_FILE",
        "TES_STAGE11_DB_PASSWORD", "TES_STAGE11_DB_PORT",
        "TES_STAGE11_STAGING_SETTINGS_FILE", "TES_STAGE11_STAGING_DATABASE_URL",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("TES_ENVIRONMENT", "development")
    calls = []

    async def ready(_env):
        if failure_phase == "postgres_readiness":
            raise RuntimeError("synthetic-sensitive-password")

    def invoke(args, *, env, suppress_output=False):
        calls.append(args)
        if ((failure_phase == "compose_up" and "up" in args)
                or (failure_phase == "schema_migration" and "upgrade" in args)
                or (failure_phase == "api_worker_e2e" and "pytest" in args)):
            raise RuntimeError("synthetic-sensitive-password")

    monkeypatch.setattr(runner, "_invoke", invoke)
    monkeypatch.setattr(runner, "_wait_for_database", ready)
    assert runner.main(["--execute-isolated"]) == 2
    printed = capsys.readouterr().out
    result = json.loads(printed.splitlines()[-1])
    assert result["failure_phase"] == failure_phase
    assert result["status"] == "ISOLATED_PROCESS_E2E_FAILED"
    assert "synthetic-sensitive-password" not in printed
    assert any("stop" in args for args in calls)
    assert all("down" not in args for args in calls)


def test_runner_succeeds_with_mocked_isolated_operations(monkeypatch, capsys):
    for key in (
        "TES_STAGE05_DATABASE_URL", "TES_STAGE11_SETTINGS_FILE",
        "TES_STAGE11_DB_PASSWORD", "TES_STAGE11_DB_PORT",
        "TES_STAGE11_STAGING_SETTINGS_FILE", "TES_STAGE11_STAGING_DATABASE_URL",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("TES_ENVIRONMENT", "development")
    calls = []

    async def ready(_env):
        pass

    def invoke(args, *, env, suppress_output=False):
        calls.append(args)
        assert suppress_output is True
        assert "down" not in args

    monkeypatch.setattr(runner, "_invoke", invoke)
    monkeypatch.setattr(runner, "_wait_for_database", ready)
    assert runner.main(["--execute-isolated"]) == 0
    printed = capsys.readouterr().out
    assert '"status": "ISOLATED_PROCESS_E2E_PASS"' in printed
    assert any("upgrade" in args for args in calls)
    assert any("pytest" in args for args in calls)
    assert any("stop" in args for args in calls)


def test_restore_opt_in_requires_execute(monkeypatch):
    monkeypatch.setattr(runner, "execute_isolated", lambda **kw: pytest.fail("must not execute"))
    with pytest.raises(SystemExit) as exc:
        runner.main(["--staging-restore"])
    assert exc.value.code == 2


def test_cleanup_failure_is_not_success(monkeypatch, capsys):
    for key in ("TES_STAGE05_DATABASE_URL", "TES_STAGE11_SETTINGS_FILE",
                "TES_STAGE11_DB_PASSWORD", "TES_STAGE11_DB_PORT",
                "TES_STAGE11_STAGING_SETTINGS_FILE", "TES_STAGE11_STAGING_DATABASE_URL",
                "TES_STAGE11_PROCESS_PROFILE", "TES_STAGE11_PROCESS_CONTRACT",
                "TES_STAGE11_RESTORE_CONTAINER_ID"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("TES_ENVIRONMENT", "development")

    async def ready(_env):
        pass

    def invoke(args, **kwargs):
        if "stop" in args:
            raise RuntimeError("synthetic-secret-marker")

    monkeypatch.setattr(runner, "_invoke", invoke)
    monkeypatch.setattr(runner, "_wait_for_database", ready)
    assert runner.main(["--execute-isolated"]) == 2
    result = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert result["failure_phase"] == "compose_stop"


def test_staging_restore_refuses_unverified_image(monkeypatch, capsys):
    from types import SimpleNamespace
    for key in ("TES_STAGE05_DATABASE_URL", "TES_STAGE11_SETTINGS_FILE",
                "TES_STAGE11_DB_PASSWORD", "TES_STAGE11_DB_PORT",
                "TES_STAGE11_STAGING_SETTINGS_FILE", "TES_STAGE11_STAGING_DATABASE_URL",
                "TES_STAGE11_PROCESS_PROFILE", "TES_STAGE11_PROCESS_CONTRACT",
                "TES_STAGE11_RESTORE_CONTAINER_ID"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("TES_ENVIRONMENT", "development")
    calls = []
    monkeypatch.setattr(runner, "_invoke", lambda args, **kw: calls.append(args))
    monkeypatch.setattr(runner.sys, "platform", "linux")
    monkeypatch.delenv("DOCKER_HOST", raising=False)
    monkeypatch.delenv("DOCKER_CONTEXT", raising=False)
    monkeypatch.setattr(runner.subprocess, "run", lambda args, **kw: SimpleNamespace(
        stdout="unix:///var/run/docker.sock" if "context" in args else "[]"))
    assert runner.main(["--execute-isolated", "--staging-restore"]) == 2
    result = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert result["failure_phase"] == "restore_image_digest"
    assert all("up" not in args for args in calls)


@pytest.mark.parametrize("platform,host,context", [
    ("win32", None, None), ("linux", "tcp://example.invalid:2375", None),
    ("linux", None, "remote-context"),
])
def test_restore_refuses_nonlocal_docker_before_any_action(monkeypatch, capsys, platform, host, context):
    for key in ("TES_STAGE05_DATABASE_URL", "TES_STAGE11_SETTINGS_FILE",
                "TES_STAGE11_DB_PASSWORD", "TES_STAGE11_DB_PORT",
                "TES_STAGE11_STAGING_SETTINGS_FILE", "TES_STAGE11_STAGING_DATABASE_URL",
                "TES_STAGE11_PROCESS_PROFILE", "TES_STAGE11_PROCESS_CONTRACT",
                "TES_STAGE11_RESTORE_CONTAINER_ID", "DOCKER_HOST", "DOCKER_CONTEXT"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("TES_ENVIRONMENT", "development")
    monkeypatch.setattr(runner.sys, "platform", platform)
    if host:
        monkeypatch.setenv("DOCKER_HOST", host)
    if context:
        monkeypatch.setenv("DOCKER_CONTEXT", context)
    monkeypatch.setattr(runner, "_invoke", lambda *a, **kw: pytest.fail("Docker forbidden"))
    monkeypatch.setattr(runner.subprocess, "run", lambda *a, **kw: pytest.fail("Docker forbidden"))
    assert runner.main(["--execute-isolated", "--staging-restore"]) == 2
    assert json.loads(capsys.readouterr().out.splitlines()[-1])["failure_phase"] == "restore_local_docker_required"

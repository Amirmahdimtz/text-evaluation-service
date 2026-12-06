"""R0-02 fail-closed staging contracts; no database or inference connection."""
from __future__ import annotations

import base64
import os

import pytest
import yaml
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from src.host.staging_runtime import validate_staging_runtime
from src.infrastructure.context.sql_db.psql_dbcontext import (
    get_runtime_database_url, get_staging_database_url, get_test_database_url,
)
from src.infrastructure.security.policy import validate_internal_endpoint
from src.infrastructure.utils.config_reader import ConfigReader, runtime_environment_allowed


@pytest.fixture
def staging_env(monkeypatch, tmp_path):
    if os.name != "posix":
        pytest.skip("Owner-only Linux staging configuration")
    for key in ("TES_STAGE11_SETTINGS_FILE", "TES_STAGE11_STAGING_SETTINGS_FILE"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("TES_ENVIRONMENT", "development")
    values = ConfigReader().settings.model_dump()
    values["staging_database_url_ref"] = "env://TES_STAGE11_STAGING_DATABASE_URL"
    values["server"]["port"] = 18081
    values["http_security"].update(
        enabled=True, issuer="synthetic-issuer", audience="synthetic-audience",
        public_key_ref="env://TES_STAGING_TEST_PUBLIC", encryption_key_ref="env://TES_STAGING_TEST_AES",
        key_id="synthetic-key", max_request_bytes=4096, max_text_characters=2048,
        max_active_jobs=4, max_requests_per_minute=100,
    )
    values["worker"].update(
        enabled=True, organization_id="synthetic-org", lease_seconds=30.0,
        heartbeat_seconds=2.0, execution_timeout_seconds=20.0, max_attempts=1,
        retry_base_seconds=0.0, retry_cap_seconds=0.0, max_inflight=1,
        max_queue_depth=4, poll_seconds=0.5, recovery_batch_size=2, drain_seconds=2.0,
    )
    values["llm"].update(
        enabled=True, endpoint="http://127.0.0.1:18082/v1", model_id="synthetic-stub",
        model_revision="synthetic-v1", credential_ref="env://TES_STAGING_TEST_MODEL",
        max_input_characters=4096, max_context_tokens=8192, max_output_tokens=512,
        timeout_seconds=4.0, max_concurrency=1, max_attempts=1, retry_backoff_seconds=0.0,
        circuit_failures=1, circuit_reset_seconds=10.0, temperature=0.0,
        thinking_mode="runtime_default",
    )
    path = tmp_path / "staging.yaml"
    path.write_text(yaml.safe_dump(values), encoding="utf-8")
    path.chmod(0o600)
    monkeypatch.setenv("TES_ENVIRONMENT", "staging")
    monkeypatch.setenv("TES_STAGE11_STAGING_SETTINGS_FILE", str(path))
    monkeypatch.setenv("TES_STAGE11_STAGING_DATABASE_URL",
                       "postgresql+asyncpg://synthetic:dummy@127.0.0.1:15432/tes_stage11_ci")
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setenv("TES_STAGING_TEST_PUBLIC", key.public_key().public_bytes(
        Encoding.PEM, PublicFormat.SubjectPublicKeyInfo).decode("ascii"))
    monkeypatch.setenv("TES_STAGING_TEST_AES", base64.b64encode(os.urandom(32)).decode())
    monkeypatch.setenv("TES_STAGING_TEST_MODEL", "synthetic-token")
    return values, path


def test_staging_validates_without_network(monkeypatch, staging_env):
    import socket
    monkeypatch.setattr(socket, "create_connection", lambda *a, **k: pytest.fail("network"))
    config = ConfigReader()
    assert config.staging_enabled and runtime_environment_allowed(config)
    assert get_staging_database_url(config) == get_runtime_database_url()
    validate_staging_runtime(config)
    with pytest.raises(ValueError, match="STAGE05_LOCAL_DATABASE_ONLY"):
        get_test_database_url()


@pytest.mark.parametrize("env", ["development", "production"])
def test_staging_file_refused_in_other_environments(monkeypatch, staging_env, env):
    monkeypatch.setenv("TES_ENVIRONMENT", env)
    with pytest.raises(ValueError, match="CONFIG_STAGING_SCOPE_INVALID"):
        ConfigReader()


def test_staging_default_and_legacy_file_do_not_activate(monkeypatch, staging_env):
    monkeypatch.delenv("TES_STAGE11_STAGING_SETTINGS_FILE")
    assert not runtime_environment_allowed(ConfigReader())
    with pytest.raises(ValueError, match="STAGE11_STAGING_DATABASE_DENIED"):
        get_staging_database_url()
    monkeypatch.setenv("TES_STAGE11_SETTINGS_FILE", str(staging_env[1]))
    with pytest.raises(ValueError, match="CONFIG_STAGE11_DEV_ONLY"):
        ConfigReader()


@pytest.mark.parametrize("dsn", [
    "postgresql+asyncpg://synthetic:dummy@10.1.1.1:5432/tes_stage11_ci",
    "postgresql+asyncpg://synthetic:dummy@localhost:5432/tes_stage11_ci",
    "postgresql+asyncpg://synthetic:dummy@127.0.0.1:5432/tes_stage05_ci",
    "postgresql+asyncpg://synthetic:dummy@127.0.0.1/tes_stage11_ci",
    "postgresql+asyncpg://synthetic@127.0.0.1:5432/tes_stage11_ci",
    "postgresql+asyncpg://synthetic:dummy@127.0.0.1:5432/tes_stage11_ci?host=external",
    "sqlite+aiosqlite:///production.db",
])
def test_staging_dsn_refuses_unsafe_targets(monkeypatch, staging_env, dsn):
    monkeypatch.setenv("TES_STAGE11_STAGING_DATABASE_URL", dsn)
    with pytest.raises(ValueError, match="^STAGE11_STAGING_DATABASE_URL_REQUIRED$"):
        get_runtime_database_url()


@pytest.mark.parametrize("section, field, value", [
    ("worker", "organization_id", "real-org"), ("worker", "max_inflight", 2),
    ("worker", "max_attempts", 2), ("llm", "max_concurrency", 2),
    ("llm", "max_attempts", 2), ("llm", "credential_ref", None),
    ("http_security", "enabled", False), ("http_security", "max_text_characters", 8192),
])
def test_staging_config_refuses_unsafe_policy(staging_env, section, field, value):
    values, path = staging_env
    values[section][field] = value
    path.write_text(yaml.safe_dump(values), encoding="utf-8")
    with pytest.raises(ValueError, match="CONFIG_STAGING_INCOMPLETE"):
        ConfigReader()


@pytest.mark.parametrize("endpoint", [
    "https://8.8.8.8:443/v1", "http://10.1.1.1:8000/v1",
    "http://127.0.0.1:18081/v1", "http://127.0.0.1:15432/v1",
])
def test_staging_preflight_rejects_bad_endpoint(staging_env, endpoint):
    values, path = staging_env
    values["llm"]["endpoint"] = endpoint
    path.write_text(yaml.safe_dump(values), encoding="utf-8")
    with pytest.raises(ValueError, match="STAGING_RUNTIME_CONFIG_INVALID"):
        validate_staging_runtime(ConfigReader())


@pytest.mark.parametrize("secret", ["TES_STAGING_TEST_PUBLIC", "TES_STAGING_TEST_AES", "TES_STAGING_TEST_MODEL"])
def test_staging_preflight_rejects_missing_secret(monkeypatch, staging_env, secret):
    monkeypatch.delenv(secret)
    with pytest.raises(ValueError, match="^STAGING_RUNTIME_CONFIG_INVALID$"):
        validate_staging_runtime(ConfigReader())


def test_loopback_exception_never_applies_to_production():
    with pytest.raises(ValueError):
        validate_internal_endpoint("http://127.0.0.1:18082/v1", environment="production",
                                   allow_staging_loopback=True)
    with pytest.raises(ValueError):
        validate_internal_endpoint("http://127.0.0.1:18082/v1", environment="staging")
    assert validate_internal_endpoint("http://127.0.0.1:18082/v1", environment="staging",
                                      allow_staging_loopback=True)

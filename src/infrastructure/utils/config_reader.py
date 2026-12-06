"""Strict, non-interpolating configuration and environment validation."""

from __future__ import annotations

import os
import stat
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from src.infrastructure.di.inject import inject

_CONFIG_DIR = Path(__file__).resolve().parents[2] / "host" / "res"
_PRIVATE_SETTINGS_ENV = "TES_STAGE11_SETTINGS_FILE"
_STAGING_SETTINGS_ENV = "TES_STAGE11_STAGING_SETTINGS_FILE"
_PRIVATE_SETTINGS_MAX_BYTES = 65536


def _read_private_stage11_settings(path: str) -> str:
    """Read an owner-only external YAML file, never following symlinks."""
    candidate = Path(path)
    if (os.name != "posix" or not hasattr(os, "O_NOFOLLOW")
            or not candidate.is_absolute()
            or candidate.is_relative_to(_CONFIG_DIR.parents[2])):
        raise ValueError("CONFIG_INVALID")
    descriptor = None
    try:
        # Reject symlinked parent paths and repository-local aliases as well.
        if candidate.resolve(strict=True) != candidate:
            raise ValueError("CONFIG_INVALID")
        descriptor = os.open(
            candidate,
            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            | getattr(os, "O_CLOEXEC", 0),
        )
        mode = os.fstat(descriptor)
        if (not stat.S_ISREG(mode.st_mode)
                or mode.st_uid != os.getuid()
                or mode.st_mode & 0o077
                or mode.st_size > _PRIVATE_SETTINGS_MAX_BYTES):
            raise ValueError("CONFIG_INVALID")
        with os.fdopen(descriptor, "r", encoding="utf-8") as stream:
            descriptor = None
            content = stream.read(_PRIVATE_SETTINGS_MAX_BYTES + 1)
        if len(content.encode("utf-8")) > _PRIVATE_SETTINGS_MAX_BYTES:
            raise ValueError("CONFIG_INVALID")
        return content
    except (OSError, UnicodeError, ValueError):
        raise ValueError("CONFIG_INVALID") from None
    finally:
        if descriptor is not None:
            os.close(descriptor)


class _StrictSettings(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class _App(_StrictSettings):
    name: str = Field(min_length=1, max_length=80)
    version: str = Field(min_length=1, max_length=40)


class _Server(_StrictSettings):
    host: str
    port: int = Field(ge=1, le=65535)

    @field_validator("host")
    @classmethod
    def check_host(cls, value: str) -> str:
        if value != "127.0.0.1":
            raise ValueError("server binds only to loopback before deployment approval")
        return value


class _Api(_StrictSettings):
    prefix: str

    @field_validator("prefix")
    @classmethod
    def check_prefix(cls, value: str) -> str:
        if not value.startswith("/") or value == "/" or value.endswith("/") or "//" in value or not value.replace("/", "").replace("_", "").isalnum():
            raise ValueError("invalid API prefix")
        return value


class _Security(_StrictSettings):
    deny_external_egress: bool

    @field_validator("deny_external_egress")
    @classmethod
    def check_egress(cls, value: bool) -> bool:
        if value is not True:
            raise ValueError("external egress must be denied")
        return value


class _Llm(_StrictSettings):
    """Disabled until an explicitly approved on-premise endpoint is configured."""
    enabled: bool = False
    endpoint: str | None = None
    model_id: str | None = None
    model_revision: str | None = None
    credential_ref: str | None = None
    max_input_characters: int | None = Field(default=None, ge=1, le=2000000)
    max_context_tokens: int | None = Field(default=None, ge=1, le=1048576)
    max_output_tokens: int | None = Field(default=None, ge=1, le=65536)
    timeout_seconds: float | None = Field(default=None, gt=0, le=300)
    max_concurrency: int | None = Field(default=None, ge=1, le=1024)
    max_attempts: int | None = Field(default=None, ge=1, le=10)
    retry_backoff_seconds: float | None = Field(default=None, ge=0, le=30)
    circuit_failures: int | None = Field(default=None, ge=1, le=100)
    circuit_reset_seconds: float | None = Field(default=None, gt=0, le=3600)
    temperature: float | None = Field(default=None, ge=0, le=2)
    thinking_mode: str | None = None
    contract_version: str = "openai-chat-json-schema-v1"

    @field_validator("thinking_mode")
    @classmethod
    def validate_thinking_mode(cls, value: str | None) -> str | None:
        if value is not None and value not in ("runtime_default", "disabled", "enabled"):
            raise ValueError("LLM_THINKING_MODE_INVALID")
        return value


class _Worker(_StrictSettings):
    """Disabled until a trusted encrypted-source executor has been approved."""
    enabled: bool = False
    organization_id: str | None = Field(default=None, min_length=1, max_length=128)
    lease_seconds: float | None = Field(default=None, gt=0, le=3600)
    heartbeat_seconds: float | None = Field(default=None, gt=0, le=3600)
    execution_timeout_seconds: float | None = Field(default=None, gt=0, le=3600)
    max_attempts: int | None = Field(default=None, ge=1, le=32767)
    retry_base_seconds: float | None = Field(default=None, ge=0, le=3600)
    retry_cap_seconds: float | None = Field(default=None, ge=0, le=3600)
    max_inflight: int | None = Field(default=None, ge=1, le=128)
    max_queue_depth: int | None = Field(default=None, ge=1, le=100000)
    poll_seconds: float | None = Field(default=None, gt=0, le=3600)
    recovery_batch_size: int | None = Field(default=None, ge=1, le=100)
    drain_seconds: float | None = Field(default=None, gt=0, le=3600)


class _HttpSecurity(_StrictSettings):
    """No valid HTTP auth or encryption without approved in-environment keys."""
    enabled: bool = False
    issuer: str | None = None
    audience: str | None = None
    public_key_ref: str | None = None
    encryption_key_ref: str | None = None
    key_id: str | None = None
    max_request_bytes: int | None = Field(default=None, ge=128, le=10000000)
    max_text_characters: int | None = Field(default=None, ge=32, le=2000000)
    max_active_jobs: int | None = Field(default=None, ge=1, le=100000)
    max_requests_per_minute: int | None = Field(default=None, ge=1, le=10000)


class Settings(_StrictSettings):
    app: _App
    server: _Server
    api: _Api
    security: _Security
    llm: _Llm = Field(default_factory=_Llm)
    worker: _Worker = Field(default_factory=_Worker)
    http_security: _HttpSecurity = Field(default_factory=_HttpSecurity)
    staging_database_url_ref: str | None = None


@inject
class ConfigReader:
    __di_singleton__ = True

    def __init__(self) -> None:
        env = os.getenv("TES_ENVIRONMENT", "development")
        if env not in ("development", "staging", "production"):
            raise ValueError("CONFIG_INVALID_ENVIRONMENT")
        self.environment = env
        filename = "appsettings.development.yaml" if env == "development" else "appsettings.yaml"
        private_file = os.environ.get(_PRIVATE_SETTINGS_ENV)
        if _PRIVATE_SETTINGS_ENV in os.environ and env != "development":
            raise ValueError("CONFIG_STAGE11_DEV_ONLY")
        staging_file = os.environ.get(_STAGING_SETTINGS_ENV)
        if staging_file is not None and (env != "staging" or private_file is not None):
            raise ValueError("CONFIG_STAGING_SCOPE_INVALID")
        self._staging_enabled = staging_file is not None
        try:
            selected_file = staging_file if self._staging_enabled else private_file
            source = (
                _read_private_stage11_settings(selected_file)
                if selected_file is not None
                else (_CONFIG_DIR / filename).read_text(encoding="utf-8")
            )
            data = yaml.safe_load(source)
            self.settings = Settings.model_validate(data)
            if self._staging_enabled:
                self._validate_staging_settings()
            elif self.settings.staging_database_url_ref is not None:
                raise ValueError("CONFIG_STAGING_SCOPE_INVALID")
        except (OSError, UnicodeError, yaml.YAMLError, ValidationError, TypeError):
            raise ValueError("CONFIG_INVALID") from None

    @property
    def staging_enabled(self) -> bool:
        return self.environment == "staging" and self._staging_enabled

    def _validate_staging_settings(self) -> None:
        """Explicit isolated synthetic staging; no implicit production activation."""
        s = self.settings
        auth, worker, llm = s.http_security, s.worker, s.llm
        if (
            s.staging_database_url_ref != "env://TES_STAGE11_STAGING_DATABASE_URL"
            or not (auth.enabled and worker.enabled and llm.enabled)
            or not worker.organization_id or not worker.organization_id.startswith("synthetic-")
            or worker.max_inflight != 1 or worker.max_attempts != 1
            or llm.max_concurrency != 1 or llm.max_attempts != 1
            or not all((auth.issuer, auth.audience, auth.public_key_ref,
                        auth.encryption_key_ref, auth.key_id, auth.max_request_bytes,
                        auth.max_text_characters, auth.max_active_jobs,
                        auth.max_requests_per_minute, llm.credential_ref))
            or llm.max_input_characters is None
            or not 32 <= llm.max_input_characters <= 100_000
            or auth.max_text_characters > llm.max_input_characters
        ):
            raise ValueError("CONFIG_STAGING_INCOMPLETE")

    def get(self, path: str) -> object:
        current: object = self.settings.model_dump()
        for key in path.split("."):
            if not isinstance(current, dict) or key not in current:
                raise KeyError("CONFIG_KEY_UNKNOWN")
            current = current[key]
        return current

    def get_api_prefix(self) -> str:
        return self.settings.api.prefix


def runtime_environment_allowed(config: ConfigReader) -> bool:
    """Preserve legacy development; staging requires an explicit validated file."""
    return config.environment == "development" or (
        config.environment == "staging" and getattr(config, "staging_enabled", False) is True
    )

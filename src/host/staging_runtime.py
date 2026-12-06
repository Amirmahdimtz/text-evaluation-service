"""No-network startup validation for explicitly isolated synthetic staging."""
from __future__ import annotations

from urllib.parse import urlsplit
from uuid import uuid4

from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from sqlalchemy.engine import make_url

from src.core.services.text_evaluation.evaluation_worker_service import WorkerPolicy
from src.infrastructure.context.sql_db.psql_dbcontext import get_staging_database_url
from src.infrastructure.providers.llm.local_llm_provider import LocalLlmProvider
from src.infrastructure.security.encrypted_content import EncryptedContentService
from src.infrastructure.security.secrets import SecretResolver
from src.infrastructure.utils.config_reader import ConfigReader


def validate_staging_runtime(config: ConfigReader) -> None:
    """Verify secrets and effective settings without connecting or running inference."""
    if not config.staging_enabled:
        raise ValueError("STAGING_NOT_APPROVED")
    try:
        s = config.settings
        db_port = make_url(get_staging_database_url(config)).port
        worker = s.worker.model_dump(exclude={"enabled", "organization_id"})
        WorkerPolicy(**worker)
        secrets = SecretResolver()
        provider = LocalLlmProvider(config, secrets)
        provider.declared_configuration()
        endpoint = urlsplit(s.llm.endpoint)
        if len({s.server.port, endpoint.port, db_port}) != 3:
            raise ValueError
        public = load_pem_public_key(secrets.resolve_reference(s.http_security.public_key_ref).encode("utf-8"))
        if not isinstance(public, RSAPublicKey) or public.key_size < 2048:
            raise ValueError
        token = secrets.resolve_reference(s.llm.credential_ref)
        if not token.strip() or any(ord(char) < 33 or ord(char) > 126 for char in token):
            raise ValueError
        encrypted = EncryptedContentService(config, secrets)
        scope = {"organization_id": s.worker.organization_id, "owner_id": "synthetic-preflight",
                 "resource_id": uuid4(), "kind": "original"}
        cipher = encrypted.encrypt(value="synthetic-preflight-only", **scope)
        if encrypted.decrypt(ciphertext=cipher, **scope) != "synthetic-preflight-only":
            raise ValueError
    except Exception:
        raise ValueError("STAGING_RUNTIME_CONFIG_INVALID") from None

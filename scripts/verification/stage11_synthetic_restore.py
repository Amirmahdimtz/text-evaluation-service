"""Internal test helper for the unique synthetic Compose database runner.

No standalone CLI or arbitrary backup/restore target. Never restore over a
database, delete data, use production keys or retain a backup outside the
owner-only temporary test directory.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from uuid import uuid4

from sqlalchemy.engine import make_url


def _docker(args: list[str], **kwargs):
    return subprocess.run(
        ["docker", *args], check=True, timeout=60,
        stderr=subprocess.DEVNULL, **kwargs,
    )


def restore_synthetic_database(*, source_url: str, container_id: str,
                               directory: Path) -> str:
    """Dump the fresh runner DB and restore into a NEW DB in that container."""
    try:
        url = make_url(source_url)
        if (os.environ.get("TES_ENVIRONMENT") != "staging"
                or os.environ.get("TES_STAGE11_PROCESS_PROFILE") != "staging"
                or os.environ.get("TES_STAGE11_RESTORE_CONTAINER_ID") != container_id
                or not re.fullmatch(r"[a-f0-9]{64}", container_id)
                or url.drivername != "postgresql+asyncpg" or url.host != "127.0.0.1"
                or url.username != "tes_stage11" or not url.password or url.query
                or not re.fullmatch(r"tes_stage11_[a-f0-9]{12}", url.database or "")
                or url.database != os.environ.get("TES_STAGE11_DB_NAME")
                or str(url.port) != os.environ.get("TES_STAGE11_DB_PORT")
                or url.password != os.environ.get("TES_STAGE11_DB_PASSWORD")
                or directory.stat().st_mode & 0o077):
            raise ValueError
        inspected = json.loads(_docker(["inspect", container_id],
                                      stdout=subprocess.PIPE).stdout)
        if len(inspected) != 1:
            raise ValueError
        info = inspected[0]
        labels = info["Config"]["Labels"]
        if (info["Id"] != container_id or info["Config"]["Image"] != "postgres:17"
                or labels.get("com.docker.compose.service") != "postgres"
                or not re.fullmatch(r"tes-stage11-[a-f0-9]{12}",
                                    labels.get("com.docker.compose.project", ""))
                or info["NetworkSettings"]["Ports"]["5432/tcp"] != [
                    {"HostIp": "127.0.0.1", "HostPort": str(url.port)}]):
            raise ValueError
        env = dict(item.split("=", 1) for item in info["Config"]["Env"] if "=" in item)
        if (env.get("POSTGRES_DB") != url.database or env.get("POSTGRES_USER") != url.username
                or env.get("POSTGRES_PASSWORD") != url.password):
            raise ValueError

        archive = directory / "synthetic-only.pgcustom"
        # Exclusive create, private mode, never overwrite a previous backup.
        fd = os.open(archive, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "wb") as stream:
            _docker(["exec", container_id, "pg_dump", "--format=custom",
                     "--no-owner", "--no-acl", "-U", url.username, "-d", url.database],
                    stdout=stream)
        if not 0 < archive.stat().st_size <= 16 * 1024 * 1024:
            raise ValueError
        digest = hashlib.sha256(archive.read_bytes()).digest()
        target = "tes_stage11_restore_" + uuid4().hex[:12]
        # createdb without --if-not-exists: any collision is a hard failure.
        _docker(["exec", container_id, "createdb", "-U", url.username,
                 "--maintenance-db", url.database, target], stdout=subprocess.DEVNULL)
        if hashlib.sha256(archive.read_bytes()).digest() != digest:
            raise ValueError
        with archive.open("rb") as stream:
            _docker(["exec", "-i", container_id, "pg_restore", "--no-owner", "--no-acl",
                     "--exit-on-error", "--single-transaction", "-U", url.username,
                     "-d", target], stdin=stream, stdout=subprocess.DEVNULL)
        return url.set(database=target).render_as_string(hide_password=False)
    except Exception:
        raise RuntimeError("STAGE11_SYNTHETIC_RESTORE_FAILED") from None

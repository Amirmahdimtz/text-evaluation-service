"""Negative tests for the narrowly scoped synthetic restore helper."""
import pytest

from scripts.verification import stage11_synthetic_restore as restore


@pytest.mark.parametrize("url", [
    "postgresql+asyncpg://tes_stage11:fake@10.0.0.1:5432/tes_stage11_0123456789ab",
    "postgresql+asyncpg://tes_stage11:fake@127.0.0.1:5432/production",
    "postgresql+asyncpg://tes_stage11:fake@127.0.0.1:5432/tes_stage11_0123456789ab",
])
def test_restore_refused_before_docker_without_matching_scope(monkeypatch, tmp_path, url):
    monkeypatch.setenv("TES_ENVIRONMENT", "staging")
    monkeypatch.setenv("TES_STAGE11_PROCESS_PROFILE", "staging")
    monkeypatch.delenv("TES_STAGE11_RESTORE_CONTAINER_ID", raising=False)
    monkeypatch.setattr(restore, "_docker", lambda *a, **k: pytest.fail("unsafe Docker action"))
    with pytest.raises(RuntimeError, match="^STAGE11_SYNTHETIC_RESTORE_FAILED$"):
        restore.restore_synthetic_database(source_url=url, container_id="a"*64, directory=tmp_path)

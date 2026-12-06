"""Wheel lock construction tests (dummy wheel bytes, never installed)."""
import hashlib

import pytest

from scripts.verification import build_r0_06_wheel_lock as lock


def test_exact_pins_and_hash(tmp_path, monkeypatch):
    root = tmp_path / "source"
    root.mkdir()
    (root / "requirements.txt").write_text("sample==1.0\n")
    (root / "requirements-dev.txt").write_text("-r requirements.txt\n")
    wheelhouse = tmp_path / "wheels"
    wheelhouse.mkdir()
    wheel = wheelhouse / "sample-1.0-py3-none-any.whl"
    wheel.write_bytes(b"synthetic only")
    monkeypatch.setattr(lock, "ROOT", root)
    assert lock.build_lock(wheelhouse) == [
        "sample==1.0 --hash=sha256:" + hashlib.sha256(wheel.read_bytes()).hexdigest()]
    wheel.unlink()
    with pytest.raises(ValueError, match="REQUIRED_WHEEL_PIN_MISSING"):
        lock.build_lock(wheelhouse)


def test_refuse_duplicate_and_unexpected_file(tmp_path, monkeypatch):
    root = tmp_path / "source"
    root.mkdir()
    (root / "requirements.txt").write_text("sample==1.0\n")
    (root / "requirements-dev.txt").write_text("-r requirements.txt\n")
    wheelhouse = tmp_path / "wheels"
    wheelhouse.mkdir()
    monkeypatch.setattr(lock, "ROOT", root)
    (wheelhouse / "sample-1.0-py3-none-any.whl").write_bytes(b"1")
    (wheelhouse / "sample-1.1-py3-none-any.whl").write_bytes(b"2")
    with pytest.raises(ValueError, match="DUPLICATE_WHEEL_DISTRIBUTION"):
        lock.build_lock(wheelhouse)
    (wheelhouse / "sample-1.1-py3-none-any.whl").unlink()
    (wheelhouse / "unexpected.txt").write_bytes(b"3")
    with pytest.raises(ValueError, match="WHEELHOUSE_ENTRY_REFUSED"):
        lock.build_lock(wheelhouse)

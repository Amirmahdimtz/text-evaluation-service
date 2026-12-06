"""Create a hash-pinned lock for a previously acquired local wheelhouse.

The lock identifies bytes, not publisher trust. No downloads or installation.
One wheel per distribution; all required direct/dev pins must be present.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]


def _canonical(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def build_lock(directory: Path) -> list[str]:
    required = {}
    for filename in ("requirements.txt", "requirements-dev.txt"):
        for raw in (ROOT / filename).read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or line == "-r requirements.txt":
                continue
            match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+!-]+)", line)
            if not match:
                raise ValueError("INVALID_REQUIREMENTS_PIN")
            name, version = _canonical(match[1]), match[2]
            if name in required and required[name] != version:
                raise ValueError("CONFLICTING_REQUIREMENTS_PIN")
            required[name] = version
    wheels = {}
    for path in sorted(directory.iterdir()):
        if path.is_symlink() or not path.is_file() or path.suffix != ".whl":
            raise ValueError("WHEELHOUSE_ENTRY_REFUSED")
        parts = path.name[:-4].split("-")
        if (len(parts) not in (5, 6)
                or not re.fullmatch(r"[A-Za-z0-9_.]+", parts[0])
                or not re.fullmatch(r"[A-Za-z0-9_.+!]+", parts[1])):
            raise ValueError("WHEEL_NAME_INVALID")
        name, version = _canonical(parts[0]), parts[1]
        if name in wheels:
            raise ValueError("DUPLICATE_WHEEL_DISTRIBUTION")
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        wheels[name] = (version, digest)
    if any(wheels.get(name, (None,))[0] != version for name, version in required.items()):
        raise ValueError("REQUIRED_WHEEL_PIN_MISSING")
    return [f"{name}=={version} --hash=sha256:{digest}"
            for name, (version, digest) in sorted(wheels.items())]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheelhouse", type=Path)
    args = parser.parse_args()
    try:
        lines = build_lock(args.wheelhouse)
    except (OSError, ValueError):
        print("WHEEL_LOCK_FAILED", file=sys.stderr)
        return 2
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

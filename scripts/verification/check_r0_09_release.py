"""R0-09 bounded repository hygiene/traceability check.

Read Git objects, not untracked workspace files. Never emit matched content,
credentials, source text or blob paths. This is a narrow automated guard,
not a complete secret scanner or data-classification certification.
"""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
RECOVERY_BASE = "47f727fccd0f8905ea892f23e4e0f46db95649d3"
MAX_BLOB = 4 * 1024 * 1024
MAX_BLOBS = 3000
MAX_COMMITS = 100
FORBIDDEN_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".sqlite", ".sqlite3", ".db",
                      ".dump", ".pgcustom", ".safetensors", ".pt", ".pth", ".gguf",
                      ".bin", ".whl", ".zip", ".tar", ".gz", ".log", ".bak"}
FORBIDDEN_DIRS = {".venv", "wheelhouse", ".pytest_cache", "__pycache__", "node_modules"}
PATTERNS = {
    "PRIVATE_KEY_BODY": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED |DSA )?PRIVATE KEY-----\s*[A-Za-z0-9+/=\r\n]{48,}-----END "),
    "GITHUB_TOKEN": re.compile(rb"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    "MODEL_HUB_TOKEN": re.compile(rb"\bhf_[A-Za-z0-9]{30,}\b"),
    "AWS_ACCESS_KEY_ID": re.compile(rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "OPENAI_KEY": re.compile(rb"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b"),
}
URL_CREDENTIAL = re.compile(rb"(?:postgresql(?:\+asyncpg)?|https?)://[^/\s:@]+:[^/\s@]+@", re.I)


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, timeout=30).stdout


def inspect_path(path: str) -> set[str]:
    p = PurePosixPath(path)
    name = p.name.lower()
    if (p.suffix.lower() in FORBIDDEN_SUFFIXES
            or name == ".env" or (name.startswith(".env.") and name != ".env.example")
            or any(part.lower() in FORBIDDEN_DIRS or part.lower().startswith(".stage04-evidence")
                   for part in p.parts)):
        return {"SENSITIVE_FILE_TYPE"}
    return set()


def inspect_blob(path: str, data: bytes) -> set[str]:
    result = {key for key, pattern in PATTERNS.items() if pattern.search(data)}
    # Runtime/config must resolve secrets at runtime. Test/CI dummy URLs are
    # intentionally out of this check, not an unrestricted claim about history.
    if path.startswith("src/") and URL_CREDENTIAL.search(data):
        result.add("RUNTIME_LITERAL_CREDENTIAL_URL")
    if b"\0" in data:
        result.add("BINARY_BLOB_REQUIRES_REVIEW")
    return result


def traceability(ledger: str, matrix: str) -> dict:
    pattern = re.compile(r"^\|\s*`(S(?:\d{2}-S11-\d{2}|11-[A-Z0-9]+-\d{2}))`\s*\|.*$", re.M)
    def rows(document):
        return [(m.group(1), m.group(0)) for m in pattern.finditer(document)]
    a, b = rows(ledger), rows(matrix)
    if (len(a) != 56 or len(b) != 56 or len({i for i, _ in a}) != 56
            or {i for i, _ in a} != {i for i, _ in b}
            or any("`PENDING_SERVER`" not in line for _, line in a + b)):
        raise ValueError("TRACEABILITY_MISMATCH")
    product = sum("`PRODUCT_TEST`" in line for _, line in b)
    organization = sum("`ORGANIZATION_HANDOVER`" in line for _, line in b)
    if (product, organization) != (40, 16):
        raise ValueError("OWNERSHIP_MISMATCH")
    return {"original_ids": 56, "product_primary": product,
            "organization_primary": organization, "real_gate_pending": 56}


def scan() -> dict:
    head = git("rev-parse", "HEAD").decode("ascii").strip()
    if not re.fullmatch(r"[a-f0-9]{40}", head):
        raise ValueError("INVALID_HEAD")
    git("merge-base", "--is-ancestor", RECOVERY_BASE, head)
    commits = git("rev-list", f"{RECOVERY_BASE}..{head}").decode("ascii").splitlines()
    if not 1 <= len(commits) <= MAX_COMMITS:
        raise ValueError("HISTORY_BOUND_EXCEEDED")
    seen = set()
    findings = Counter()
    for commit in [RECOVERY_BASE, *commits]:
        for raw in git("ls-tree", "-r", "-z", commit).split(b"\0"):
            if not raw:
                continue
            meta, path_bytes = raw.split(b"\t", 1)
            mode, kind, oid = meta.decode("ascii").split()
            path = path_bytes.decode("utf-8")
            key = (oid, path, mode)
            if key in seen:
                continue
            seen.add(key)
            if len(seen) > MAX_BLOBS:
                raise ValueError("BLOB_COUNT_LIMIT")
            findings.update(inspect_path(path))
            if kind != "blob" or mode not in ("100644", "100755"):
                findings["NONREGULAR_TRACKED_ENTRY"] += 1
                continue
            size = int(git("cat-file", "-s", oid))
            if size > MAX_BLOB:
                findings["OVERSIZE_BLOB_REQUIRES_REVIEW"] += 1
                continue
            data = git("cat-file", "blob", oid)
            if len(data) != size:
                raise ValueError("BLOB_SIZE_MISMATCH")
            findings.update(inspect_blob(path, data))
    ledger = git("show", head + ":docs/verification/01_test_strategy_and_traceability.md").decode("utf-8")
    matrix = git("show", head + ":docs/verification/14_stage11_product_handoff_scope_matrix.md").decode("utf-8")
    return {"status": "RELEASE_STATIC_GUARD_PASS" if not findings else "RELEASE_REVIEW_REQUIRED",
            "source_commit": head, "history_base": RECOVERY_BASE,
            "recovery_commits": len(commits), "blob_path_versions_scanned": len(seen),
            "findings": dict(sorted(findings.items())), "traceability": traceability(ledger, matrix),
            "scope": "BASE_TREE_AND_RECOVERY_HISTORY_KNOWN_PATTERNS_ONLY",
            "full_history_before_base_scanned": False,
            "confidential_data_certification": False}


def main() -> int:
    try:
        result = scan()
    except Exception:
        print(json.dumps({"status": "RELEASE_AUDIT_FAILED"}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "RELEASE_STATIC_GUARD_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

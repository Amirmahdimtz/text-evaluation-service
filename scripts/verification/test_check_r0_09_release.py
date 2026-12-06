"""Static audit guard tests. All sentinel strings are synthetic."""
from __future__ import annotations

import unittest
from scripts.verification.check_r0_09_release import inspect_blob, inspect_path, traceability


class ReleaseGuardTest(unittest.TestCase):
    def test_refuse_sensitive_paths(self):
        for path in ("local/.env", "private/secret.pem", "data/restore.pgcustom",
                     "models/model.safetensors", "wheelhouse/demo.whl", ".venv/bin/python"):
            self.assertIn("SENSITIVE_FILE_TYPE", inspect_path(path))
        self.assertEqual(inspect_path("src/host/res/appsettings.yaml"), set())
        self.assertEqual(inspect_path(".env.example"), set())

    def test_token_patterns_and_redacted_category(self):
        sample = b"ghp_" + b"A" * 36
        self.assertEqual(inspect_blob("docs/a.md", sample), {"GITHUB_TOKEN"})
        self.assertEqual(inspect_blob("docs/a.md", b"hf_" + b"A" * 36), {"MODEL_HUB_TOKEN"})
        pem = b"-----BEGIN " + b"PRIVATE KEY-----\n" + b"A" * 64 + b"\n-----END PRIVATE KEY-----"
        self.assertIn("PRIVATE_KEY_BODY", inspect_blob("docs/a.md", pem))

    def test_runtime_literal_credential(self):
        url = b"postgresql+asyncpg://synthetic:dummy@127.0.0.1:5432/tes_test"
        self.assertEqual(inspect_blob("src/host/res/example.yaml", url),
                         {"RUNTIME_LITERAL_CREDENTIAL_URL"})
        self.assertEqual(inspect_blob("tests/test_example.py", url), set())
        self.assertEqual(inspect_blob("src/example.py", b"env://DATABASE_URL"), set())

    def test_binary_is_not_silently_skipped(self):
        self.assertIn("BINARY_BLOB_REQUIRES_REVIEW", inspect_blob("fixture.txt", b"\x00"))

    def test_traceability_refuses_missing_or_duplicated_id(self):
        ids = [f"S04-S11-{i:02}" for i in range(1, 57)]
        a = "\n".join(f"| `{i}` | `PENDING_SERVER` |" for i in ids)
        b = "\n".join(f"| `{i}` | `{'PRODUCT_TEST' if j < 40 else 'ORGANIZATION_HANDOVER'}` | `PENDING_SERVER` |"
                      for j, i in enumerate(ids))
        self.assertEqual(traceability(a, b)["original_ids"], 56)
        with self.assertRaises(ValueError):
            traceability(a, b.replace(ids[-1], ids[0]))
        with self.assertRaises(ValueError):
            traceability(a, b.replace("`PENDING_SERVER`", "`PASS`", 1))

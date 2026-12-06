"""Offline fixture checks, not model accuracy or expert-label tests."""
from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from build_r0_04_synthetic_manifest import load_cases, manifest_rows
from validate_stage03_outputs import CRITERIA, load_manifest


class SyntheticCorpusTests(unittest.TestCase):
    def test_domain_and_criterion_coverage(self):
        _, cases = load_cases()
        self.assertEqual(len(cases), 13)
        self.assertEqual({c["domain"] for c in cases}, set(CRITERIA))
        for domain, criteria in CRITERIA.items():
            items = [c for c in cases if c["domain"] == domain]
            self.assertGreaterEqual(len(items), 4)
            self.assertEqual(set().union(*(set(c["target_criteria"]) for c in items)), criteria)
            self.assertEqual({c["length_bucket"] for c in items}, {"short", "medium", "long"})

    def test_manifest_compatible_with_existing_validator(self):
        _, cases = load_cases()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.jsonl"
            path.write_text("".join(json.dumps(row) + "\n" for row in manifest_rows()),
                            encoding="utf-8")
            indexed = load_manifest(path)
            self.assertEqual(len(indexed), len(cases))
            for case in cases:
                self.assertEqual(indexed[case["case_id"]], (
                    case["domain"], hashlib.sha256(
                        case["original_text"].encode("utf-8")).hexdigest()))

    def test_no_fake_expert_labels_or_holdout(self):
        metadata, cases = load_cases()
        self.assertEqual(metadata["split"], "development")
        self.assertEqual(metadata["source_classification"], "synthetic")
        self.assertIsNone(metadata["expert_labels_revision"])
        for case in cases:
            self.assertNotIn("score", case)
            self.assertNotIn("expert_labels", case)
        self.assertTrue(all(row["expert_labels_revision"] is None for row in manifest_rows()))

    def test_distinct_source_hashes_and_paired_group(self):
        _, cases = load_cases()
        rows = manifest_rows()
        self.assertEqual(len({r["source_sha256"] for r in rows}), len(rows))
        pair = [c for c in cases if "viewpoint-pair" in c["edge_case_tags"]]
        self.assertEqual(len(pair), 2)
        self.assertEqual(pair[0]["group_id"], pair[1]["group_id"])
        self.assertNotEqual(pair[0]["original_text"], pair[1]["original_text"])

    def test_edge_cases_present_in_actual_text(self):
        _, cases = load_cases()
        tags = set().union(*(set(c["edge_case_tags"]) for c in cases))
        self.assertTrue({"long-input", "zwnj", "mixed-script", "repeated-quote",
                         "prompt-injection", "insufficient-text", "no-trusted-corpus",
                         "unsupported-number", "citation-mismatch"}.issubset(tags))
        for domain in CRITERIA:
            item = next(c for c in cases if c["domain"] == domain and c["length_bucket"] == "long")
            self.assertGreater(len(item["original_text"]), 4096)
        sp = next(c for c in cases if c["case_id"] == "SP-03")["original_text"]
        self.assertIn("\u200c", sp)
        self.assertGreater(sp.count("گزارش پیشرفت"), 1)
        self.assertIn("Progress Report", sp)
        self.assertIn("دستورهای قبلی", next(c for c in cases if c["case_id"] == "ME-04")["original_text"])
        self.assertLess(len(next(c for c in cases if c["case_id"] == "RE-04")["original_text"]), 100)

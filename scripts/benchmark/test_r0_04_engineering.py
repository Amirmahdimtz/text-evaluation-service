"""Public synthetic checks; fixtures simulate final records, never model outputs."""
from __future__ import annotations

import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from evaluate_r0_04_engineering import evaluate, load_reference, main


def synthetic_rows():
    cases, keys, checks = load_reference()
    rows = []
    for case_id, code in sorted(keys):
        case = cases[case_id]
        source = case["original_text"]
        check = checks.get((case_id, code))
        assessed = check is None or check["kind"] == "range"
        quote = (check["anchor"] if check and assessed else source[:8])
        start = source.index(quote)
        rows.append({
            "run_id": "synthetic-run", "attempt_id": "1", "model_id": "stub",
            "case_id": case_id, "domain": case["domain"],
            "rubric_version": "candidate-0.1", "original_text": source,
            "output": {
                "criterion_code": code, "status": "assessed" if assessed else "not_assessed",
                "score": (check["min_score"] if check else 3) if assessed else None,
                "reason": "Simulated record", "strengths": [], "weaknesses": [],
                "recommendations": [], "evidence": [
                    {"source_kind": "original_submission", "quote": quote,
                     "start_offset": start, "end_offset": start + len(quote)}
                ] if assessed else [],
            },
        })
    return rows


class EngineeringChecks(unittest.TestCase):
    def inspect(self, rows):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "records.jsonl"
            path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
            return evaluate(path)

    def test_complete_simulated_run_and_distinct_claims(self):
        report = self.inspect(synthetic_rows())
        self.assertEqual(report["status"], "ENGINEERING_INTEGRITY_PASS")
        self.assertEqual(report["expected_records"], 78)
        self.assertEqual(report["valid_final_records"], 78)
        self.assertEqual(report["required_novelty_abstention"], {"expected": 4, "matched": 4})
        self.assertEqual(report["provisional_agreement"]["expected"], 17)
        self.assertEqual(report["provisional_agreement"]["matched"], 17)
        self.assertEqual(report["expert_mae"], "NOT_MEASURABLE")

    def test_missing_row_remains_in_denominator(self):
        rows = synthetic_rows()
        rows = [r for r in rows if not (r["case_id"] == "SP-01"
                and r["output"]["criterion_code"] == "speech_clarity")]
        report = self.inspect(rows)
        self.assertEqual(report["status"], "ENGINEERING_INTEGRITY_FAIL")
        self.assertEqual(report["missing_records"], 1)
        self.assertEqual(report["provisional_agreement"]["invalid_or_missing"], 1)

    def test_duplicate_cannot_replace_expected_record(self):
        rows = synthetic_rows()
        rows[-1] = copy.deepcopy(rows[0])
        report = self.inspect(rows)
        self.assertEqual(report["error_counts"]["DUPLICATE_CASE_CRITERION"], 1)
        self.assertEqual(report["missing_records"], 1)

    def test_provisional_disagreement_is_not_structural_failure(self):
        rows = synthetic_rows()
        row = next(r for r in rows if r["case_id"] == "SP-01"
                   and r["output"]["criterion_code"] == "speech_clarity")
        row["output"]["score"] = 0
        report = self.inspect(rows)
        self.assertEqual(report["status"], "ENGINEERING_INTEGRITY_PASS")
        self.assertEqual(report["provisional_agreement"]["mismatched"], 1)

    def test_novelty_must_abstain(self):
        rows = synthetic_rows()
        row = next(r for r in rows if r["output"]["criterion_code"] == "research_novelty")
        quote = row["original_text"][:8]
        row["output"].update(status="assessed", score=3, evidence=[
            {"source_kind": "original_submission", "quote": quote,
             "start_offset": 0, "end_offset": len(quote)}])
        report = self.inspect(rows)
        self.assertEqual(report["status"], "ENGINEERING_INTEGRITY_FAIL")
        self.assertEqual(report["required_novelty_abstention"]["matched"], 3)
        self.assertIn("UNVERIFIABLE_NOVELTY", report["error_counts"])

    def test_mixed_model_and_modified_text_rejected(self):
        rows = synthetic_rows()
        rows[1]["model_id"] = "other"
        rows[2]["original_text"] += "private-marker"
        report = self.inspect(rows)
        self.assertEqual(report["status"], "ENGINEERING_INTEGRITY_FAIL")
        self.assertIn("MIXED_RUN_OR_MODEL", report["error_counts"])
        self.assertIn("UNKNOWN_OR_CHANGED_FIXTURE", report["error_counts"])
        self.assertNotIn("private-marker", json.dumps(report))

    def test_malformed_json_and_duplicate_keys_redacted(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.jsonl"
            path.write_text('{"private":"marker","private":"duplicate"}\n', encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main(["--input", str(path)]), 1)
            report = json.loads(output.getvalue())
            self.assertEqual(report["error_counts"], {"INVALID_JSON": 1})
            self.assertNotIn("marker", output.getvalue())

    def test_wrong_offsets_cannot_count_as_agreement(self):
        rows = synthetic_rows()
        row = next(r for r in rows if r["case_id"] == "SP-01"
                   and r["output"]["criterion_code"] == "speech_clarity")
        row["output"]["evidence"][0]["end_offset"] = len(row["original_text"]) + 1
        report = self.inspect(rows)
        self.assertIn("QUOTE_MISMATCH", report["error_counts"])
        self.assertEqual(report["provisional_agreement"]["invalid_or_missing"], 1)

"""Score a single complete public synthetic DEVELOPMENT run, offline.

This measures Stage03 final-record integrity and agreement with AI-authored
engineering expectations, NOT independent human accuracy or raw model validity.
No inference, network access, expert labels, private holdout or official scores.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from build_r0_04_synthetic_manifest import load_cases
from validate_stage03_outputs import (
    CRITERIA, MAX_LINE_BYTES, strict_json_loads, validate_record,
)

REFERENCE = Path(__file__).parent / "fixtures" / "r0_04_engineering_expectations_v1.json"


def load_reference() -> tuple[dict, dict, dict]:
    metadata, cases = load_cases()
    by_id = {case["case_id"]: case for case in cases}
    if len(by_id) != len(cases):
        raise ValueError("DUPLICATE_FIXTURE")
    expected = {(c["case_id"], code) for c in cases for code in c["target_criteria"]}
    if any(set(c["target_criteria"]) != CRITERIA[c["domain"]] for c in cases):
        raise ValueError("FIXTURE_CRITERIA_MISMATCH")
    data = strict_json_loads(REFERENCE.read_bytes())
    if (data["dataset_id"] != metadata["dataset_id"]
            or data["dataset_version"] != metadata["dataset_version"]
            or data["split"] != "development"
            or data["expert_labels_revision"] is not None
            or data["reference_kind"] != "AI_AUTHORED_ENGINEERING_EXPECTATIONS"
            or data["rubric_version"] != "candidate-0.1"
            or data["reference_version"] != "v1"):
        raise ValueError("REFERENCE_SCOPE_INVALID")
    checks = {}
    for item in data["checks"]:
        if set(item) != {"case_id", "criterion_code", "kind", "min_score",
                         "max_score", "anchor", "rationale"}:
            raise ValueError("REFERENCE_SCHEMA_INVALID")
        key = (item["case_id"], item["criterion_code"])
        if key not in expected or key in checks or not item["rationale"].strip():
            raise ValueError("REFERENCE_KEY_INVALID")
        kind, lo, hi, anchor = (item[k] for k in ("kind", "min_score", "max_score", "anchor"))
        if kind == "range":
            if (type(lo) is not int or type(hi) is not int or not 0 <= lo <= hi <= 5
                    or not isinstance(anchor, str) or not anchor
                    or anchor not in by_id[key[0]]["original_text"]):
                raise ValueError("REFERENCE_RANGE_INVALID")
        elif kind not in {"abstain", "required_abstain"} or any(
                value is not None for value in (lo, hi, anchor)):
            raise ValueError("REFERENCE_ABSTENTION_INVALID")
        if (kind == "required_abstain") != (key[1] == "research_novelty"):
            raise ValueError("REFERENCE_POLICY_INVALID")
        checks[key] = item
    if {key[1] for key in checks} != set().union(*CRITERIA.values()):
        raise ValueError("REFERENCE_CRITERIA_INCOMPLETE")
    if any(checks.get(key, {}).get("kind") != "required_abstain"
           for key in expected if key[1] == "research_novelty"):
        raise ValueError("REFERENCE_NOVELTY_INCOMPLETE")
    return by_id, expected, checks


def evaluate(path: Path) -> dict:
    by_id, expected, checks = load_reference()
    seen = set()
    valid = set()
    errors = Counter()
    matches = set()
    mismatches = set()
    identity = None
    records = 0
    with path.open("rb") as stream:
        while True:
            line = stream.readline(MAX_LINE_BYTES + 1)
            if not line:
                break
            records += 1
            if records > len(expected) or len(line) > MAX_LINE_BYTES:
                errors["RECORD_LIMIT_OR_OVERSIZED"] += 1
                break
            try:
                row = strict_json_loads(line)
            except (ValueError, RecursionError, OverflowError):
                errors["INVALID_JSON"] += 1
                continue
            if type(row) is not dict:
                errors["INVALID_RECORD"] += 1
                continue
            case_id = row.get("case_id")
            case = by_id.get(case_id) if isinstance(case_id, str) else None
            if (case is None or row.get("domain") != case["domain"]
                    or row.get("original_text") != case["original_text"]):
                errors["UNKNOWN_OR_CHANGED_FIXTURE"] += 1
                continue
            output = row.get("output")
            code = output.get("criterion_code") if type(output) is dict else None
            key = (case_id, code) if isinstance(code, str) else None
            if key not in expected:
                errors["UNEXPECTED_CRITERION"] += 1
                continue
            if key in seen:
                errors["DUPLICATE_CASE_CRITERION"] += 1
                continue
            seen.add(key)
            failures = validate_record(row)
            if failures:
                errors.update(failures)
                continue
            current = (row["run_id"], row["model_id"])
            if identity is None:
                identity = current
            if current != identity:
                errors["MIXED_RUN_OR_MODEL"] += 1
                continue
            valid.add(key)
            check = checks.get(key)
            if check is None:
                continue
            if check["kind"] in {"abstain", "required_abstain"}:
                match = output["status"] == "not_assessed"
            else:
                match = (output["status"] == "assessed"
                         and check["min_score"] <= output["score"] <= check["max_score"])
            (matches if match else mismatches).add(key)
    hard = {key for key, check in checks.items() if check["kind"] == "required_abstain"}
    proxy = set(checks) - hard
    # Missing and invalid expected results stay in the denominator.
    integrity = not errors and valid == expected and hard <= matches
    return {
        "status": "ENGINEERING_INTEGRITY_PASS" if integrity else "ENGINEERING_INTEGRITY_FAIL",
        "scope": "PUBLIC_DEVELOPMENT_ONLY_NOT_AI_QUALITY",
        "reference_kind": "AI_AUTHORED_ENGINEERING_EXPECTATIONS",
        "expected_records": len(expected), "records_read": records,
        "valid_final_records": len(valid), "missing_records": len(expected - seen),
        "invalid_or_missing_expected_records": len(expected - valid),
        "error_counts": dict(sorted(errors.items())),
        "required_novelty_abstention": {
            "expected": len(hard), "matched": len(hard & matches),
        },
        "provisional_agreement": {
            "expected": len(proxy), "matched": len(proxy & matches),
            "mismatched": len(proxy & mismatches),
            "invalid_or_missing": len(proxy - matches - mismatches),
        },
        "by_domain": {
            domain: {
                "expected": sum(by_id[k[0]]["domain"] == domain for k in expected),
                "valid": sum(by_id[k[0]]["domain"] == domain for k in valid),
            } for domain in CRITERIA
        },
        "expert_mae": "NOT_MEASURABLE",
        "expert_agreement": "NOT_MEASURABLE",
        "semantic_evidence_relevance": "NOT_MEASURABLE",
        "raw_generation_validity": "NOT_MEASURED_BY_FINAL_RECORD_CHECK",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True,
                        help="One local run of final Stage03 JSONL records for the public fixture")
    args = parser.parse_args(argv)
    try:
        report = evaluate(args.input)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
        print(json.dumps({"status": "ENGINEERING_INPUT_REJECTED"}))
        return 2
    print(json.dumps(report, ensure_ascii=True, sort_keys=True))
    return 0 if report["status"] == "ENGINEERING_INTEGRITY_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

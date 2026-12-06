"""Emit the manifest for the checked-in PUBLIC synthetic R0-04 development fixture only.

No input paths, model calls, external data, or expert labels are accepted.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from validate_stage03_outputs import CRITERIA, strict_json_loads

FIXTURE = Path(__file__).parent / "fixtures" / "r0_04_synthetic_development_v1.json"


def load_cases() -> tuple[dict, list[dict]]:
    data = strict_json_loads(FIXTURE.read_bytes())
    cases = data.pop("cases")
    if (data["source_classification"] != "synthetic"
            or data["split"] != "development"
            or data["expert_labels_revision"] is not None):
        raise ValueError("SYNTHETIC_DEVELOPMENT_ONLY")
    return data, cases


def manifest_rows() -> list[dict]:
    metadata, cases = load_cases()
    rows = []
    for case in cases:
        if set(case["target_criteria"]) != CRITERIA[case["domain"]]:
            raise ValueError("FIXTURE_CRITERIA_MISMATCH")
        rows.append({
            **metadata,
            **{key: case[key] for key in ("case_id", "group_id", "domain",
                "length_bucket", "quality_bucket", "edge_case_tags")},
            "source_sha256": hashlib.sha256(
                case["original_text"].encode("utf-8")).hexdigest(),
        })
    return rows


if __name__ == "__main__":
    for row in manifest_rows():
        print(json.dumps(row, ensure_ascii=True, sort_keys=True))

"""Strict Stage07 per-criterion model output; scoring and relevance belong to Stage08."""
from __future__ import annotations

import json
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

OFFSET_CONTRACT_V1 = "openai-chat-json-schema-v1"
QUOTE_CONTRACT_V2 = "openai-chat-quote-only-v2"


class OriginalEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    source_kind: Literal["original_submission"]
    quote: str = Field(min_length=1, max_length=4096)
    start_offset: int = Field(strict=True, ge=0)
    end_offset: int = Field(strict=True, ge=1)


class _CriterionContent(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    criterion_code: str = Field(min_length=2, max_length=100, pattern=r"^[a-z][a-z0-9_]*$")
    status: Literal["assessed", "not_assessed"]
    score: int | None = Field(default=None, strict=True, ge=0, le=5)
    reason: str = Field(min_length=1, max_length=4096)
    strengths: list[str] = Field(max_length=32)
    weaknesses: list[str] = Field(max_length=32)
    recommendations: list[str] = Field(max_length=32)

    def _check_status_and_content(self, evidence: list) -> None:
        if self.status == "assessed":
            if self.score is None or not evidence:
                raise ValueError("LLM_ASSESSMENT_EVIDENCE_REQUIRED")
        elif self.score is not None or evidence:
            raise ValueError("LLM_ABSTENTION_MUST_BE_EMPTY")
        if not self.reason.strip():
            raise ValueError("LLM_EMPTY_REASON")
        for items in (self.strengths, self.weaknesses, self.recommendations):
            if any(not isinstance(x, str) or not x.strip() or len(x) > 1000 for x in items):
                raise ValueError("LLM_INVALID_COMMENT")


class CriterionInference(_CriterionContent):
    # Preserve the exact v1 JSON Schema fingerprint: a docstring becomes
    # a JSON Schema description and changes the historical wire contract.
    evidence: list[OriginalEvidence] = Field(max_length=32)

    @model_validator(mode="after")
    def check_status(self) -> "CriterionInference":
        self._check_status_and_content(self.evidence)
        return self


class QuoteOnlyCriterionInference(_CriterionContent):
    """Candidate v2 wire contract: Python supplies source kind and offsets."""

    # Explicit null is mandatory for abstention; missing score is invalid.
    score: int | None = Field(strict=True, ge=0, le=5)
    evidence: list[Annotated[str, Field(min_length=1, max_length=4096)]] = Field(max_length=32)

    @model_validator(mode="after")
    def check_status(self) -> "QuoteOnlyCriterionInference":
        self._check_status_and_content(self.evidence)
        if len(set(self.evidence)) != len(self.evidence):
            raise ValueError("LLM_DUPLICATE_EVIDENCE")
        return self


def quote_only_wire_schema() -> dict:
    """Root object plus mutually exclusive status constraints for live feasibility trials.

    Runtime schema compatibility is NOT assumed; the typed decoder remains authoritative.
    """
    schema = QuoteOnlyCriterionInference.model_json_schema()
    schema["anyOf"] = [
        {"properties": {"status": {"const": "assessed"},
                        "score": {"type": "integer", "minimum": 0, "maximum": 5},
                        "evidence": {"minItems": 1}}},
        {"properties": {"status": {"const": "not_assessed"},
                        "score": {"type": "null"},
                        "evidence": {"maxItems": 0}}},
    ]
    return schema


def source_anchor_unique(*, source_text: str, quote: str) -> tuple[int, int]:
    """Exact unique Python codepoint match, including overlapping duplicates."""
    if not isinstance(quote, str) or not 1 <= len(quote) <= 4096:
        raise ValueError("LLM_QUOTE_INVALID")
    start = source_text.find(quote)
    if start < 0:
        raise ValueError("LLM_QUOTE_NOT_FOUND")
    if source_text.find(quote, start + 1) >= 0:
        raise ValueError("LLM_QUOTE_AMBIGUOUS")
    return start, start + len(quote)


def _parse_criterion_json(raw: str, *, max_response_bytes: int) -> object:
    """Shared bounded parser; never coerce or salvage an incomplete response."""
    if not isinstance(raw, str):
        raise ValueError("LLM_INVALID_JSON")
    try:
        if len(raw.encode("utf-8")) > max_response_bytes:
            raise ValueError("LLM_RESPONSE_TOO_LARGE")

        def unique_pairs(pairs):
            seen = {}
            for key, value in pairs:
                if key in seen:
                    raise ValueError("LLM_DUPLICATE_JSON_KEY")
                seen[key] = value
            return seen

        def reject_constant(_):
            raise ValueError("LLM_NONFINITE_JSON_NUMBER")

        return json.loads(raw, object_pairs_hook=unique_pairs,
                          parse_constant=reject_constant)
    except (UnicodeError, RecursionError, OverflowError):
        raise ValueError("LLM_INVALID_JSON") from None


def _validate_grounding(result: CriterionInference, *, expected_code: str,
                        source_text: str) -> CriterionInference:
    if result.criterion_code != expected_code:
        raise ValueError("LLM_WRONG_CRITERION")
    for ev in result.evidence:
        # Python slices clamp out-of-range ends: verify bounds explicitly.
        if not 0 <= ev.start_offset < ev.end_offset <= len(source_text):
            raise ValueError("LLM_QUOTE_OFFSET_INVALID")
        if source_text[ev.start_offset:ev.end_offset] != ev.quote:
            if ev.quote not in source_text:
                raise ValueError("LLM_QUOTE_NOT_FOUND")
            raise ValueError("LLM_QUOTE_OFFSET_INVALID")
    return result


def decode_criterion_response(raw: str, *, expected_code: str, source_text: str,
                              max_response_bytes: int) -> CriterionInference:
    """Decode original offset wire contract, with strict original-source grounding."""
    parsed = _parse_criterion_json(raw, max_response_bytes=max_response_bytes)
    result = CriterionInference.model_validate(parsed)
    return _validate_grounding(result, expected_code=expected_code, source_text=source_text)


def decode_quote_only_response(raw: str, *, expected_code: str, source_text: str,
                                max_response_bytes: int) -> CriterionInference:
    """Decode candidate v2 and independently validate the complete application record."""
    parsed = _parse_criterion_json(raw, max_response_bytes=max_response_bytes)
    wire = QuoteOnlyCriterionInference.model_validate(parsed)
    if wire.criterion_code != expected_code:
        raise ValueError("LLM_WRONG_CRITERION")
    evidence = []
    for quote in wire.evidence:
        start, end = source_anchor_unique(source_text=source_text, quote=quote)
        evidence.append({"source_kind": "original_submission", "quote": quote,
                         "start_offset": start, "end_offset": end})
    result = CriterionInference.model_validate({
        **wire.model_dump(exclude={"evidence"}), "evidence": evidence,
    })
    return _validate_grounding(result, expected_code=expected_code, source_text=source_text)

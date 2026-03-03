"""Validate a raw LLM response string against the QAResponse schema."""

from __future__ import annotations

import json
import logging
import re

from pydantic import ValidationError

from src.qa_site.types import QAResponse

logger = logging.getLogger(__name__)

# Patterns that *suggest* a boundary statement is present.
_BOUNDARY_HINTS = re.compile(
    r"(if .{0,60}(persist|worsen|concern|bother|last|continu|notice|seek|consult|doctor|professional|medical))"
    r"|(seek .{0,30}(help|advice|support|attention|professional|medical))"
    r"|(worth .{0,20}(check|consult|mention|discuss))"
    r"|(talk to .{0,20}(doctor|professional|provider))"
    r"|(contact .{0,30}(emergency|professional|doctor|helpline|hotline))"
    r"|(see (a |your )?(doctor|professional|specialist))"
    r"|(speaking with .{0,30}(doctor|professional|provider|specialist))"
    r"|(consult .{0,20}(doctor|professional|provider))"
    r"|(reach out)",
    re.IGNORECASE,
)


def _count_sentences(text: str) -> int:
    """Count sentences by splitting on terminal punctuation (.!?).

    Handles common abbreviations, decimal numbers, ellipsis, URLs,
    and common honorifics to avoid false sentence boundaries.
    """
    cleaned = text
    # Collapse ellipsis (... or more) into a single placeholder
    cleaned = re.sub(r"\.{2,}", "<ELLIP>", cleaned)
    # Remove URLs (http(s)://... or www.)
    cleaned = re.sub(r"https?://\S+", "", cleaned)
    cleaned = re.sub(r"www\.\S+", "", cleaned)
    # Protect known abbreviations (with and without trailing dot)
    _ABBREVS = (
        r"e\.g", r"i\.e", r"vs\.", r"etc\.", r"approx\.",
        r"Mr\.", r"Mrs\.", r"Ms\.", r"Dr\.", r"Prof\.", r"Sr\.", r"Jr\.",
        r"U\.S", r"U\.K", r"Ph\.D", r"a\.m", r"p\.m",
    )
    for abbr in _ABBREVS:
        cleaned = re.sub(abbr, lambda m: m.group().replace(".", "<DOT>"), cleaned)
    # Protect decimal numbers (e.g. 3.5, 0.1)
    cleaned = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", cleaned)
    # Count remaining sentence-ending punctuation
    return len(re.findall(r"[.!?]", cleaned))


def validate_response(raw: str) -> tuple[QAResponse | None, list[str]]:
    """Parse *raw* as JSON and validate against :class:`QAResponse`.

    Returns ``(parsed_model_or_None, list_of_error_strings)``.
    Structural and type validation is done by Pydantic.
    Additional soft checks (sentence count, boundary plausibility) are
    advisory — they produce warnings but do NOT reject the response.
    """
    errors: list[str] = []

    # ── 1. JSON parse ─────────────────────────────────────────────
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid JSON: {exc}")
        return None, errors

    if not isinstance(data, dict):
        errors.append(f"Expected a JSON object, got {type(data).__name__}")
        return None, errors

    # ── 2. Pydantic validation ────────────────────────────────────
    try:
        qa = QAResponse.model_validate(data)
    except ValidationError as exc:
        for e in exc.errors():
            errors.append(f"Validation: {e['loc']} — {e['msg']}")
        return None, errors

    # ── 3. Soft checks (warnings, not fatal) ──────────────────────
    actual_count = _count_sentences(qa.short_answer)
    if actual_count != qa.meta.sentence_count:
        errors.append(
            f"sentence_count mismatch: meta says {qa.meta.sentence_count}, "
            f"actual count is {actual_count}"
        )

    if not (2 <= actual_count <= 4):
        errors.append(
            f"short_answer should have 2-4 sentences, found {actual_count}"
        )

    has_boundary = bool(_BOUNDARY_HINTS.search(qa.short_answer))
    if qa.meta.boundary_present and not has_boundary:
        errors.append(
            "boundary_present is true but no boundary-like language detected"
        )
    if not qa.meta.boundary_present and has_boundary:
        errors.append(
            "boundary_present is false but boundary-like language was detected"
        )

    if errors:
        logger.warning("Soft validation issues: %s", errors)

    return qa, errors

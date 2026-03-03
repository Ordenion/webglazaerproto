"""Orchestrate generation for a single question.

    prompt_loader  →  provider.generate()  →  raw text
                                            ↓
                                      validate  →  retry once on failure
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from src.qa_site.prompt_loader import render_input
from src.qa_site.types import QAResponse
from src.qa_site.validate import validate_response

if TYPE_CHECKING:
    from src.qa_site.providers.base import Provider
    from src.qa_site.types import QueryInput

logger = logging.getLogger(__name__)


def generate_one(
    query: QueryInput,
    system: str,
    input_template: str,
    provider: Provider,
    response_schema: type | None = QAResponse,
) -> tuple[str | None, QAResponse | None, list[str]]:
    """Generate and validate a single answer.

    Returns ``(raw_text, parsed_QAResponse_or_None, error_list)``.

    On validation failure the function retries **once**, appending the
    validation error to the *input* (not the instructions) so the model
    can self-correct.
    """
    user_msg = render_input(input_template, query.question, query.topic)

    # ── First attempt ─────────────────────────────────────────────
    raw = provider.generate(system, user_msg, response_schema=response_schema)
    parsed, errors = validate_response(raw)

    if parsed is not None and not _has_hard_errors(errors):
        return raw, parsed, errors

    # ── Retry (once) ──────────────────────────────────────────────
    brief = "; ".join(errors[:3])  # keep the retry hint short
    retry_msg = (
        f"{user_msg}\n\n"
        f"[Validation failed: {brief}. Fix and return valid JSON.]"
    )
    logger.info("Retrying question '%s' — errors: %s", query.question, brief)

    raw = provider.generate(system, retry_msg, response_schema=response_schema)
    parsed, errors = validate_response(raw)

    if parsed is None:
        logger.error(
            "Question failed after retry: '%s'. Errors: %s",
            query.question,
            errors,
        )

    return raw, parsed, errors


def _has_hard_errors(errors: list[str]) -> bool:
    """Return True if errors contain a hard failure (not just soft warnings)."""
    hard_prefixes = ("Invalid JSON", "Expected a JSON", "Validation:")
    return any(e.startswith(hard_prefixes) for e in errors)

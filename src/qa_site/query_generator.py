"""Generate user questions for a given business topic via LLM."""

from __future__ import annotations

import logging
from pathlib import Path

from src.qa_site.prompt_loader import load_prompt_pack, render_template
from src.qa_site.providers.base import Provider
from src.qa_site.types import GeneratedQueries, QueryInput

logger = logging.getLogger(__name__)


def generate_queries(
    topic: str,
    num_queries: int,
    provider: Provider,
    prompts_root: Path,
) -> list[QueryInput]:
    """Ask the LLM to produce *num_queries* user questions about *topic*.

    The company description is intentionally NOT passed — only the
    business topic is used, so generated questions stay generic and
    free of company-specific details.
    """
    pack_dir = prompts_root / "generate_queries"
    system_msg, input_template = load_prompt_pack(pack_dir)
    user_msg = render_template(
        input_template,
        topic=topic,
        num_queries=str(num_queries),
    )

    raw = provider.generate(
        system=system_msg,
        user=user_msg,
        response_schema=GeneratedQueries,
    )

    result = GeneratedQueries.model_validate_json(raw)
    logger.info("Generated %d queries for topic '%s'", len(result.queries), topic)
    return result.queries

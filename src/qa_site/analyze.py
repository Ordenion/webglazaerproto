"""Analyse a scraped website to extract company description & business topic."""

from __future__ import annotations

import logging
from pathlib import Path

from src.qa_site.prompt_loader import load_prompt_pack, render_template
from src.qa_site.providers.base import Provider
from src.qa_site.types import SiteAnalysis

logger = logging.getLogger(__name__)


def analyze_site(
    content: str,
    provider: Provider,
    prompts_root: Path,
) -> SiteAnalysis:
    """Send scraped *content* to the LLM and return a :class:`SiteAnalysis`.

    Uses the ``analyze_site`` prompt pack from *prompts_root*.
    The prompt explicitly instructs the model to exclude PII.
    """
    pack_dir = prompts_root / "analyze_site"
    system_msg, input_template = load_prompt_pack(pack_dir)
    user_msg = render_template(input_template, content=content)

    raw = provider.generate(
        system=system_msg,
        user=user_msg,
        response_schema=SiteAnalysis,
    )

    analysis = SiteAnalysis.model_validate_json(raw)
    logger.info(
        "Site analysis: company=%s, topic=%s",
        analysis.company_name,
        analysis.business_topic,
    )
    return analysis

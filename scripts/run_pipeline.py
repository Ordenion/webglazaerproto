"""Unified CLI — scrape a website, analyse it, generate queries, and build the QA site.

Usage::

    python scripts/run_pipeline.py https://example.com
    python scripts/run_pipeline.py https://example.com --config config/runtime.json
    python scripts/run_pipeline.py https://example.com --num-queries 20
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="Scrape a site → analyse → generate queries → build QA pages",
    )
    parser.add_argument(
        "url",
        help="URL of the website to analyse (e.g. https://example.com)",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/runtime.json"),
        help="Path to runtime.json (default: config/runtime.json)",
    )
    parser.add_argument(
        "--num-queries",
        type=int,
        default=None,
        help="Override number of queries to generate (default: from config)",
    )
    args = parser.parse_args()

    # Logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
        datefmt="%H:%M:%S",
    )
    logger = logging.getLogger("run_pipeline")

    config_path = args.config.resolve()
    if not config_path.exists():
        logger.error("Config file not found: %s", config_path)
        sys.exit(1)

    # Deferred imports — keep startup fast and let dotenv load first
    import json

    from src.qa_site.analyze import analyze_site
    from src.qa_site.data_store import save_all
    from src.qa_site.pipeline import run as run_build
    from src.qa_site.providers import get_provider
    from src.qa_site.query_generator import generate_queries
    from src.qa_site.scrape import scrape_site
    from src.qa_site.types import RuntimeConfig

    # ── 1. Load config ────────────────────────────────────────────
    project_root = config_path.parent.parent
    raw_cfg = json.loads(config_path.read_text(encoding="utf-8"))
    config = RuntimeConfig(**raw_cfg)

    if args.num_queries is not None:
        config.num_queries = args.num_queries

    provider = get_provider(config)
    prompts_root = project_root / "prompts"
    data_dir = project_root / config.data_dir

    # ── 2. Scrape ─────────────────────────────────────────────────
    logger.info("Step 1/4 — Scraping %s", args.url)
    content = scrape_site(args.url)

    if not content.strip():
        logger.error("No content extracted from %s", args.url)
        sys.exit(1)

    # ── 3. Analyse site ──────────────────────────────────────────
    logger.info("Step 2/4 — Analysing site content with GPT")
    analysis = analyze_site(content, provider, prompts_root)

    # ── 4. Generate queries ───────────────────────────────────────
    logger.info(
        "Step 3/4 — Generating %d queries for topic: '%s'",
        config.num_queries,
        analysis.business_topic,
    )
    queries = generate_queries(
        topic=analysis.business_topic,
        num_queries=config.num_queries,
        provider=provider,
        prompts_root=prompts_root,
    )

    # ── 5. Save data files ────────────────────────────────────────
    saved = save_all(
        company_name=analysis.company_name,
        description=analysis.description,
        topic=analysis.business_topic,
        queries=queries,
        data_dir=data_dir,
    )

    logger.info("Saved data files:")
    for label, path in saved.items():
        logger.info("  %s → %s", label, path)

    # ── 6. Run QA build pipeline ──────────────────────────────────
    logger.info("Step 4/4 — Building QA site from generated queries")
    queries_json = saved["queries_json"]
    run_folder = run_build(config_path, queries_path=queries_json)

    print(f"\n✔  Pipeline complete!")
    print(f"   Company:    {analysis.company_name}")
    print(f"   Topic:      {analysis.business_topic}")
    print(f"   Queries:    {len(queries)}")
    print(f"   Data:       {data_dir}")
    print(f"   Site built → {run_folder}")


if __name__ == "__main__":
    main()

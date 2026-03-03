"""Full pipeline: config → ingest → generate/validate → render → export."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from src.qa_site.export import export_run
from src.qa_site.generate import generate_one
from src.qa_site.ingest import load_queries
from src.qa_site.normalize import slugify
from src.qa_site.prompt_loader import hash_prompt_pack, load_prompt_pack
from src.qa_site.providers import get_provider
from src.qa_site.run_manager import (
    cache_key_for,
    check_cache,
    generate_run_id,
    write_cache,
)
from src.qa_site.types import QAResponse, RunManifest, RuntimeConfig
from src.qa_site.validate import validate_response

logger = logging.getLogger(__name__)


def run(config_path: Path, *, queries_path: Path | None = None) -> Path:
    """Execute the full pipeline and return the path to the run folder.

    Parameters
    ----------
    config_path : Path
        Path to ``runtime.json``.
    queries_path : Path | None
        Optional override for the queries JSON file.  When provided the
        pipeline uses this file instead of the default ``data/queries.json``.

    Steps
    -----
    1. Load runtime config.
    2. Load prompt pack + compute hashes.
    3. Ingest + deduplicate queries.
    4. Initialise provider.
    5. Per query: cache check → generate → validate → cache write.
    6. Render HTML.
    7. Export run folder + manifest.
    """
    # ── 1. Config ─────────────────────────────────────────────────
    project_root = config_path.resolve().parent.parent
    raw_cfg = json.loads(config_path.read_text(encoding="utf-8"))
    config = RuntimeConfig(**raw_cfg)

    # ── 2. Prompt pack ────────────────────────────────────────────
    pack_dir = project_root / "prompts" / config.prompt_pack
    system_msg, input_template = load_prompt_pack(pack_dir)
    prompt_hashes = hash_prompt_pack(pack_dir)

    # ── 3. Queries ────────────────────────────────────────────────
    q_path = queries_path if queries_path is not None else project_root / "data" / "queries.json"
    queries = load_queries(q_path)

    # ── 4. Provider ───────────────────────────────────────────────
    provider = get_provider(config)

    # ── 5. Per-query processing ───────────────────────────────────
    cache_dir = project_root / config.cache_dir
    results: list[tuple[str, QAResponse]] = []
    validation_errors: list[dict] = []
    cache_hits = 0
    cache_misses = 0

    for qi in queries:
        slug = slugify(qi.question)
        key = cache_key_for(
            question=qi.question,
            topic=qi.topic,
            prompt_hashes=prompt_hashes,
            provider=config.provider,
            model=config.model,
            temperature=config.temperature,
            max_output_tokens=config.max_output_tokens,
        )

        # -- cache check --
        cached = check_cache(key, cache_dir)
        if cached is not None and cached.parsed is not None and cached.valid:
            logger.info("Cache hit for '%s'", qi.question)
            results.append((slug, cached.parsed))
            cache_hits += 1
            continue

        cache_misses += 1
        logger.info("Generating answer for '%s'", qi.question)

        raw, parsed, errors = generate_one(
            query=qi,
            system=system_msg,
            input_template=input_template,
            provider=provider,
            response_schema=QAResponse,
        )

        # Write to cache regardless (stores raw + parsed + errors)
        if raw is not None:
            write_cache(
                key=key,
                raw=raw,
                parsed=parsed,
                valid=parsed is not None,
                errors=errors,
                cache_dir=cache_dir,
            )

        if parsed is not None:
            results.append((slug, parsed))
        else:
            validation_errors.append({
                "question": qi.question,
                "errors": errors,
            })

    # ── 6 & 7. Export ─────────────────────────────────────────────
    run_id = generate_run_id()
    date_str = datetime.now(tz=timezone.utc).strftime(config.date_format)
    output_dir = project_root / config.output_dir

    manifest = RunManifest(
        run_id=run_id,
        date=date_str,
        prompt_pack=config.prompt_pack,
        prompt_hashes=prompt_hashes,
        provider=config.provider,
        model=config.model,
        params={
            "temperature": config.temperature,
            "max_output_tokens": config.max_output_tokens,
        },
        queries=queries,
        validation_errors=validation_errors,
        cache_hits=cache_hits,
        cache_misses=cache_misses,
    )

    run_folder = export_run(
        date=date_str,
        run_id=run_id,
        results=results,
        manifest=manifest,
        output_dir=output_dir,
        run_id_prefix=config.run_id_prefix,
    )

    logger.info(
        "Pipeline complete — %d pages, %d errors, %d cache hits, %d misses",
        len(results),
        len(validation_errors),
        cache_hits,
        cache_misses,
    )
    return run_folder

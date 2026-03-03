"""Write run artifacts to the outputs directory."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from src.qa_site.render_html import render_page
from src.qa_site.types import QAResponse, RunManifest

logger = logging.getLogger(__name__)


def export_run(
    date: str,
    run_id: str,
    results: list[tuple[str, QAResponse]],
    manifest: RunManifest,
    output_dir: Path,
    run_id_prefix: str = "run",
) -> Path:
    """Write all artifacts into ``output_dir/date/prefix-run_id/``.

    *results* is a list of ``(slug, QAResponse)`` pairs.
    Each HTML page is fully self-contained (inline CSS, no external refs).

    Returns the path to the run folder.
    """
    run_folder = output_dir / date / f"{run_id_prefix}-{run_id}"
    pages_dir = run_folder / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)

    # ── Individual pages (self-contained) ─────────────────────────
    all_responses: list[dict] = []

    for slug, qa in results:
        html = render_page(h1=qa.h1, short_answer=qa.short_answer)
        (pages_dir / f"{slug}.html").write_text(html, encoding="utf-8")
        all_responses.append(qa.model_dump())

    # ── JSON outputs ──────────────────────────────────────────────
    (run_folder / "index.json").write_text(
        json.dumps(all_responses, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (run_folder / "run.json").write_text(
        manifest.model_dump_json(indent=2),
        encoding="utf-8",
    )

    logger.info("Exported %d pages to %s", len(results), run_folder)
    return run_folder

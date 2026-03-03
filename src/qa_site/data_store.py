"""Persist analysis results and generated queries to Markdown files."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from src.qa_site.normalize import slugify
from src.qa_site.types import QueryInput

logger = logging.getLogger(__name__)

_SUB_DIRS = {
    "description": "descriptions",
    "topic": "topics",
    "queries": "queries",
}


def _ensure_dirs(data_dir: Path) -> dict[str, Path]:
    """Create sub-directories under *data_dir* and return their paths."""
    dirs: dict[str, Path] = {}
    for key, name in _SUB_DIRS.items():
        d = data_dir / name
        d.mkdir(parents=True, exist_ok=True)
        dirs[key] = d
    return dirs


def save_description(
    company_slug: str, company_name: str, description: str, data_dir: Path
) -> Path:
    """Write ``data/descriptions/{slug}_description.md``."""
    dirs = _ensure_dirs(data_dir)
    path = dirs["description"] / f"{company_slug}_description.md"
    content = f"# {company_name} — Company Description\n\n{description}\n"
    path.write_text(content, encoding="utf-8")
    logger.info("Saved description → %s", path)
    return path


def save_topic(
    company_slug: str, company_name: str, topic: str, data_dir: Path
) -> Path:
    """Write ``data/topics/{slug}_topic.md``."""
    dirs = _ensure_dirs(data_dir)
    path = dirs["topic"] / f"{company_slug}_topic.md"
    content = f"# {company_name} — Business Topic\n\n{topic}\n"
    path.write_text(content, encoding="utf-8")
    logger.info("Saved topic → %s", path)
    return path


def save_queries_md(
    company_slug: str,
    company_name: str,
    queries: list[QueryInput],
    data_dir: Path,
) -> Path:
    """Write ``data/queries/{slug}_queries.md`` (human-readable)."""
    dirs = _ensure_dirs(data_dir)
    path = dirs["queries"] / f"{company_slug}_queries.md"

    lines = [f"# {company_name} — Generated Queries\n"]
    for i, q in enumerate(queries, 1):
        topic_note = f"  *({q.topic})*" if q.topic else ""
        lines.append(f"{i}. {q.question}{topic_note}")
    lines.append("")  # trailing newline

    path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Saved queries (md) → %s", path)
    return path


def save_queries_json(
    company_slug: str, queries: list[QueryInput], data_dir: Path
) -> Path:
    """Write ``data/queries/{slug}_queries.json`` (pipeline-compatible)."""
    dirs = _ensure_dirs(data_dir)
    path = dirs["queries"] / f"{company_slug}_queries.json"
    payload = [q.model_dump() for q in queries]
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    logger.info("Saved queries (json) → %s", path)
    return path


def save_all(
    company_name: str,
    description: str,
    topic: str,
    queries: list[QueryInput],
    data_dir: Path,
) -> dict[str, Path]:
    """Persist description, topic, and queries; return dict of saved paths."""
    slug = slugify(company_name)
    return {
        "description": save_description(slug, company_name, description, data_dir),
        "topic": save_topic(slug, company_name, topic, data_dir),
        "queries_md": save_queries_md(slug, company_name, queries, data_dir),
        "queries_json": save_queries_json(slug, queries, data_dir),
    }

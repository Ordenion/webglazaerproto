"""Load and deduplicate queries from data/queries.json."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from src.qa_site.types import QueryInput

logger = logging.getLogger(__name__)


def load_queries(path: Path) -> list[QueryInput]:
    """Read *path*, parse each object as a :class:`QueryInput`, deduplicate.

    Deduplication is based on the normalised (stripped, lowercased) question
    text.  If duplicates are found they are logged and silently dropped.
    """
    if not path.exists():
        raise FileNotFoundError(f"Queries file not found: {path}")

    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("queries.json must be a JSON array")

    seen: set[str] = set()
    queries: list[QueryInput] = []

    for idx, item in enumerate(raw):
        qi = QueryInput(**item)
        # normalise whitespace
        qi.question = " ".join(qi.question.split())
        qi.topic = qi.topic.strip()

        key = qi.question.lower()
        if key in seen:
            logger.warning("Duplicate question at index %d, skipping: %s", idx, qi.question)
            continue
        seen.add(key)
        queries.append(qi)

    logger.info("Loaded %d unique queries from %s", len(queries), path)
    return queries

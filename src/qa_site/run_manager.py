"""Cache layer and run-ID generation.

Cache key = SHA-256(question + topic + prompt_hashes + provider + model +
                    temperature + max_output_tokens)

Each cache entry stores *both* the raw LLM response string and the parsed
QAResponse (if valid), so HTML can be rebuilt without re-calling the API.
"""

from __future__ import annotations

import hashlib
import json
import logging
import uuid
from pathlib import Path

from src.qa_site.types import CacheEntry

logger = logging.getLogger(__name__)


def generate_run_id() -> str:
    """Return first 8 hex chars of a UUID4."""
    return uuid.uuid4().hex[:8]


def _build_cache_key(
    question: str,
    topic: str,
    prompt_hashes: dict[str, str],
    provider: str,
    model: str,
    temperature: float,
    max_output_tokens: int,
) -> str:
    """Compute a deterministic SHA-256 cache key."""
    parts = [
        question,
        topic,
        json.dumps(prompt_hashes, sort_keys=True),
        provider,
        model,
        str(temperature),
        str(max_output_tokens),
    ]
    payload = "|".join(parts)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def cache_key_for(
    question: str,
    topic: str,
    prompt_hashes: dict[str, str],
    provider: str,
    model: str,
    temperature: float,
    max_output_tokens: int,
) -> str:
    """Public wrapper around :func:`_build_cache_key`."""
    return _build_cache_key(
        question, topic, prompt_hashes, provider, model, temperature, max_output_tokens,
    )


def check_cache(key: str, cache_dir: Path) -> CacheEntry | None:
    """Return a :class:`CacheEntry` if *key* exists on disk, else ``None``."""
    path = cache_dir / f"{key}.json"
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        entry = CacheEntry.model_validate(data)
        logger.debug("Cache hit: %s", key[:12])
        return entry
    except Exception:
        logger.warning("Corrupt cache entry %s — ignoring", key[:12])
        return None


def write_cache(
    key: str,
    raw: str,
    parsed: object | None,
    valid: bool,
    errors: list[str],
    cache_dir: Path,
) -> None:
    """Persist a cache entry to ``cache_dir/key.json``."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    entry = CacheEntry(
        raw=raw,
        parsed=parsed,  # type: ignore[arg-type]
        valid=valid,
        errors=errors,
    )
    path = cache_dir / f"{key}.json"
    path.write_text(entry.model_dump_json(indent=2), encoding="utf-8")
    logger.debug("Cache write: %s", key[:12])

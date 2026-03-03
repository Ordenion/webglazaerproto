"""Text normalisation helpers — slugs, H1 cleanup, etc."""

from __future__ import annotations

import re
import unicodedata


def slugify(text: str, max_length: int = 80) -> str:
    """Convert *text* to a URL-safe slug.

    * NFKD-normalise, strip accents
    * Lowercase, replace non-alphanumeric runs with ``-``
    * Collapse consecutive hyphens, strip leading/trailing hyphens
    * Truncate to *max_length* on a word boundary when possible
    """
    if not text:
        return "untitled"

    # Normalise unicode → ASCII-ish
    nfkd = unicodedata.normalize("NFKD", text)
    ascii_text = nfkd.encode("ascii", "ignore").decode("ascii")

    # Lowercase, replace non-alnum with hyphens
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower())
    slug = slug.strip("-")

    # Truncate on word boundary
    if len(slug) > max_length:
        slug = slug[:max_length].rsplit("-", 1)[0]
        slug = slug.strip("-")

    return slug or "untitled"


def clean_for_h1(text: str) -> str:
    """Lightly clean *text* for use as an H1 fallback.

    * Collapse whitespace
    * Ensure the string ends with ``?``
    """
    cleaned = " ".join(text.split())
    if cleaned and not cleaned.endswith("?"):
        cleaned += "?"
    return cleaned

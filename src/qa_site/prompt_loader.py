"""Load prompt packs from disk and render templates.

A prompt pack is a directory containing:
  - instructions.txt  (system message)
  - input.txt         (user message template with {{topic}} / {{question}})

This module knows nothing about any LLM provider.
"""

from __future__ import annotations

import hashlib
from pathlib import Path


def load_prompt_pack(pack_dir: Path) -> tuple[str, str]:
    """Return (instructions, input_template) read from *pack_dir*."""
    instructions_path = pack_dir / "instructions.txt"
    input_path = pack_dir / "input.txt"

    if not instructions_path.exists():
        raise FileNotFoundError(f"Missing instructions.txt in {pack_dir}")
    if not input_path.exists():
        raise FileNotFoundError(f"Missing input.txt in {pack_dir}")

    instructions = instructions_path.read_text(encoding="utf-8")
    input_template = input_path.read_text(encoding="utf-8")
    return instructions, input_template


def render_input(template: str, question: str, topic: str = "") -> str:
    """Substitute ``{{question}}`` and ``{{topic}}`` in *template*."""
    rendered = template.replace("{{question}}", question)
    rendered = rendered.replace("{{topic}}", topic)
    return rendered


def render_template(template: str, **kwargs: str) -> str:
    """Substitute all ``{{key}}`` placeholders in *template* with *kwargs* values.

    A more generic version of :func:`render_input` that works with any
    set of placeholder names.
    """
    rendered = template
    for key, value in kwargs.items():
        rendered = rendered.replace("{{" + key + "}}", value)
    return rendered


def hash_prompt_pack(pack_dir: Path) -> dict[str, str]:
    """Return SHA-256 hex digests keyed by filename for every file in *pack_dir*."""
    hashes: dict[str, str] = {}
    for path in sorted(pack_dir.iterdir()):
        if path.is_file():
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            hashes[path.name] = digest
    return hashes

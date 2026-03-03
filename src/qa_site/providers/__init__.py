"""Provider factory."""

from __future__ import annotations

from src.qa_site.types import RuntimeConfig

from .base import Provider
from .openai_responses import OpenAIProvider
from .other_provider_stub import StubProvider


def get_provider(config: RuntimeConfig) -> Provider:
    """Return a concrete :class:`Provider` for the given *config*."""
    name = config.provider.lower()
    if name == "openai":
        return OpenAIProvider(config)
    if name == "stub":
        return StubProvider(config)
    raise ValueError(
        f"Unknown provider '{config.provider}'. "
        "Available: openai, stub."
    )

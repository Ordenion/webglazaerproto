"""Stub provider for future LLM integrations (Anthropic, local, etc.)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .base import Provider

if TYPE_CHECKING:
    from src.qa_site.types import RuntimeConfig


class StubProvider(Provider):
    """Placeholder — raises on use. Swap in a real implementation later."""

    def __init__(self, config: RuntimeConfig) -> None:
        super().__init__(config)

    def generate(
        self,
        system: str,
        user: str,
        response_schema: type | None = None,
    ) -> str:
        raise NotImplementedError(
            "StubProvider is a placeholder. "
            "Implement a concrete provider in src/qa_site/providers/ "
            "and register it in __init__.py:get_provider()."
        )

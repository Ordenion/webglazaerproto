"""Abstract base class for LLM providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.qa_site.types import RuntimeConfig


class Provider(ABC):
    """Minimal interface every LLM provider must implement."""

    def __init__(self, config: RuntimeConfig) -> None:
        self.config = config

    @abstractmethod
    def generate(
        self,
        system: str,
        user: str,
        response_schema: type | None = None,
    ) -> str:
        """Send *system* + *user* messages and return the raw text response.

        If *response_schema* is given and the provider supports structured
        outputs, use it to constrain the response format.
        """

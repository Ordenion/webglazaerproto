"""OpenAI provider using the Responses API with Structured Outputs."""

from __future__ import annotations

import logging
import time
from typing import Any, TYPE_CHECKING

from openai import OpenAI, APITimeoutError, RateLimitError, APIConnectionError, APIStatusError

from .base import Provider

if TYPE_CHECKING:
    from src.qa_site.types import RuntimeConfig

logger = logging.getLogger(__name__)


def _enforce_strict_schema(schema: dict[str, Any]) -> dict[str, Any]:
    """Make a Pydantic JSON schema compatible with OpenAI Structured Outputs.

    OpenAI strict mode requires on every object node:
    - ``"additionalProperties": false``
    - ``"required"`` listing **all** property keys (no optional fields)
    - no ``"default"`` values on any property

    Also inlines any ``$defs`` / ``$ref`` so the schema is self-contained.
    """
    defs = schema.pop("$defs", {})

    def _resolve(node: Any) -> Any:
        if not isinstance(node, dict):
            return node

        # Resolve $ref → inline from $defs
        if "$ref" in node:
            ref_name = node["$ref"].rsplit("/", 1)[-1]
            if ref_name in defs:
                node = defs[ref_name].copy()
            else:
                return node

        # Recurse into properties & enforce strict requirements
        if node.get("type") == "object" or "properties" in node:
            node["additionalProperties"] = False
            if "properties" in node:
                node["properties"] = {
                    k: _resolve(v) for k, v in node["properties"].items()
                }
                # All properties must be required (strict mode)
                node["required"] = list(node["properties"].keys())
                # Strip default values (not allowed in strict mode)
                for prop in node["properties"].values():
                    prop.pop("default", None)

        # Recurse into array items
        if "items" in node:
            node["items"] = _resolve(node["items"])

        # anyOf / oneOf / allOf
        for combo_key in ("anyOf", "oneOf", "allOf"):
            if combo_key in node:
                node[combo_key] = [_resolve(item) for item in node[combo_key]]

        return node

    return _resolve(schema)


class OpenAIProvider(Provider):
    """Calls the OpenAI Responses API.

    When *response_schema* is supplied, the request uses **Structured Outputs**
    so the model is forced to return JSON matching the Pydantic schema.
    """

    def __init__(self, config: RuntimeConfig) -> None:
        super().__init__(config)
        self._client = OpenAI()  # reads OPENAI_API_KEY from env

    # ------------------------------------------------------------------ #

    def generate(
        self,
        system: str,
        user: str,
        response_schema: type | None = None,
    ) -> str:
        """Call the Responses API and return the text output."""
        input_messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

        kwargs: dict = {
            "model": self.config.model,
            "input": input_messages,
            "temperature": self.config.temperature,
            "max_output_tokens": self.config.max_output_tokens,
        }

        # Structured Outputs — forces the model to conform to a JSON schema
        if response_schema is not None:
            schema = response_schema.model_json_schema()
            schema = _enforce_strict_schema(schema)
            kwargs["text"] = {
                "format": {
                    "type": "json_schema",
                    "name": response_schema.__name__,
                    "schema": schema,
                    "strict": True,
                },
            }

        logger.debug(
            "OpenAI request: model=%s, temperature=%s, max_output_tokens=%s",
            self.config.model,
            self.config.temperature,
            self.config.max_output_tokens,
        )

        text = self._call_with_retry(**kwargs)
        logger.debug("OpenAI response length: %d chars", len(text))
        return text

    # ------------------------------------------------------------------ #

    def _call_with_retry(
        self,
        *,
        max_retries: int = 3,
        base_delay: float = 1.0,
        **kwargs: Any,
    ) -> str:
        """Call the Responses API with exponential backoff on transient errors."""
        retryable = (APITimeoutError, RateLimitError, APIConnectionError)
        last_exc: Exception | None = None

        for attempt in range(1, max_retries + 1):
            try:
                response = self._client.responses.create(**kwargs)
                return response.output_text
            except retryable as exc:
                last_exc = exc
                if attempt == max_retries:
                    break
                delay = base_delay * (2 ** (attempt - 1))
                logger.warning(
                    "OpenAI transient error (attempt %d/%d): %s — retrying in %.1fs",
                    attempt, max_retries, exc, delay,
                )
                time.sleep(delay)
            except APIStatusError:
                raise  # non-transient (auth errors, bad request, etc.)

        raise RuntimeError(
            f"OpenAI API failed after {max_retries} attempts"
        ) from last_exc

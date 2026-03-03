"""Pydantic models for the QA pipeline."""

from __future__ import annotations

from pydantic import BaseModel, Field


# ── LLM response schema ──────────────────────────────────────────────

class QAMeta(BaseModel):
    """Metadata block inside a QA answer."""

    topic: str = ""
    boundary_present: bool = False
    sentence_count: int = 0


class QAResponse(BaseModel):
    """Single QA answer returned by the LLM.

    Field order matters only at serialisation time — the validator does NOT
    enforce key order because JSON objects are unordered by spec.
    """

    h1: str
    short_answer: str
    meta: QAMeta


# ── Pipeline input ────────────────────────────────────────────────────

class QueryInput(BaseModel):
    """One question coming from data/queries.json."""

    question: str
    topic: str = ""


# ── Runtime configuration ─────────────────────────────────────────────

class RuntimeConfig(BaseModel):
    """Mirrors config/runtime.json."""

    provider: str = "openai"
    model: str = "gpt-4o"
    temperature: float = 0.4
    max_output_tokens: int = 1024
    prompt_pack: str = "qa_short_v1"
    output_dir: str = "outputs"
    cache_dir: str = "cache"
    date_format: str = "%Y-%m-%d"
    run_id_prefix: str = "run"
    num_queries: int = 15
    data_dir: str = "data"


# ── Cache entry ───────────────────────────────────────────────────────

class CacheEntry(BaseModel):
    """Stored in cache/{hash}.json — keeps both raw and parsed forms."""

    raw: str
    parsed: QAResponse | None = None
    valid: bool = False
    errors: list[str] = Field(default_factory=list)


# ── Run manifest ──────────────────────────────────────────────────────

class RunManifest(BaseModel):
    """Written to run.json inside each run folder."""

    run_id: str
    date: str
    prompt_pack: str
    prompt_hashes: dict[str, str] = Field(default_factory=dict)
    provider: str
    model: str
    params: dict = Field(default_factory=dict)
    queries: list[QueryInput] = Field(default_factory=list)
    validation_errors: list[dict] = Field(default_factory=list)
    cache_hits: int = 0
    cache_misses: int = 0


# ── Site analysis ─────────────────────────────────────────────────────

class SiteAnalysis(BaseModel):
    """GPT analysis of a website — no PII allowed."""

    company_name: str
    description: str
    business_topic: str


# ── Generated queries wrapper ────────────────────────────────────────

class GeneratedQueries(BaseModel):
    """Wrapper for GPT-generated query list (structured output)."""

    queries: list[QueryInput]
    cache_misses: int = 0

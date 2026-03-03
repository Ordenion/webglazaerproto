"""Tests for src.qa_site.run_manager (cache logic)."""

import json
from pathlib import Path

from src.qa_site.run_manager import cache_key_for, check_cache, generate_run_id, write_cache
from src.qa_site.types import QAResponse, QAMeta


_COMMON_KWARGS = dict(
    question="Why do I wake up?",
    topic="sleep",
    prompt_hashes={"instructions.txt": "abc123", "input.txt": "def456"},
    provider="openai",
    model="gpt-4o",
    temperature=0.4,
    max_output_tokens=1024,
)


class TestCacheKey:
    def test_deterministic(self):
        k1 = cache_key_for(**_COMMON_KWARGS)
        k2 = cache_key_for(**_COMMON_KWARGS)
        assert k1 == k2

    def test_changes_on_model(self):
        k1 = cache_key_for(**_COMMON_KWARGS)
        k2 = cache_key_for(**{**_COMMON_KWARGS, "model": "gpt-3.5-turbo"})
        assert k1 != k2

    def test_changes_on_temperature(self):
        k1 = cache_key_for(**_COMMON_KWARGS)
        k2 = cache_key_for(**{**_COMMON_KWARGS, "temperature": 0.9})
        assert k1 != k2

    def test_changes_on_question(self):
        k1 = cache_key_for(**_COMMON_KWARGS)
        k2 = cache_key_for(**{**_COMMON_KWARGS, "question": "Different?"})
        assert k1 != k2


class TestCacheRoundtrip:
    def test_write_then_read(self, tmp_path: Path):
        key = "deadbeef1234"
        qa = QAResponse(
            h1="Test?",
            short_answer="Answer.",
            meta=QAMeta(topic="t", boundary_present=False, sentence_count=1),
        )
        write_cache(key, '{"raw": "data"}', qa, valid=True, errors=[], cache_dir=tmp_path)

        entry = check_cache(key, tmp_path)
        assert entry is not None
        assert entry.valid is True
        assert entry.parsed is not None
        assert entry.parsed.h1 == "Test?"

    def test_miss_returns_none(self, tmp_path: Path):
        assert check_cache("nonexistent", tmp_path) is None


class TestRunId:
    def test_length(self):
        rid = generate_run_id()
        assert len(rid) == 8

    def test_hex(self):
        rid = generate_run_id()
        int(rid, 16)  # should not raise

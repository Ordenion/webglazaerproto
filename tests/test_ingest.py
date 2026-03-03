"""Tests for src.qa_site.ingest."""

import json
from pathlib import Path

from src.qa_site.ingest import load_queries


class TestLoadQueries:
    def test_deduplicates(self, tmp_queries_file: Path):
        queries = load_queries(tmp_queries_file)
        assert len(queries) == 2  # 3rd is a duplicate of 1st

    def test_strips_whitespace(self, tmp_queries_file: Path):
        queries = load_queries(tmp_queries_file)
        for q in queries:
            assert q.question == q.question.strip()
            assert "  " not in q.question

    def test_missing_file_raises(self, tmp_path: Path):
        try:
            load_queries(tmp_path / "nope.json")
            assert False, "should raise"
        except FileNotFoundError:
            pass

    def test_non_array_raises(self, tmp_path: Path):
        path = tmp_path / "bad.json"
        path.write_text('{"question": "hi"}', encoding="utf-8")
        try:
            load_queries(path)
            assert False, "should raise"
        except ValueError:
            pass

    def test_empty_array(self, tmp_path: Path):
        path = tmp_path / "empty.json"
        path.write_text("[]", encoding="utf-8")
        queries = load_queries(path)
        assert queries == []

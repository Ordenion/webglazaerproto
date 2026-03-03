"""Shared pytest fixtures."""

from __future__ import annotations

import json
import pytest
from pathlib import Path


@pytest.fixture()
def tmp_prompt_pack(tmp_path: Path) -> Path:
    """Create a minimal prompt pack in a temp directory."""
    pack = tmp_path / "test_pack"
    pack.mkdir()
    (pack / "instructions.txt").write_text("You are a test assistant.", encoding="utf-8")
    (pack / "input.txt").write_text(
        "Topic (optional): {{topic}}\nUser question: {{question}}\n\nReturn the JSON.",
        encoding="utf-8",
    )
    return pack


@pytest.fixture()
def sample_qa_dict() -> dict:
    """A valid QAResponse as a plain dict."""
    return {
        "h1": "Why Do I Wake Up at 3 AM?",
        "short_answer": (
            "Waking up around 3 AM is a common sleep pattern that many people experience. "
            "It is often linked to natural sleep cycles, stress, or changes in blood sugar levels. "
            "If it happens frequently and affects your daily energy, consider speaking with a healthcare provider."
        ),
        "meta": {
            "topic": "sleep",
            "boundary_present": True,
            "sentence_count": 3,
        },
    }


@pytest.fixture()
def sample_qa_json(sample_qa_dict: dict) -> str:
    """The sample QA dict as a JSON string."""
    return json.dumps(sample_qa_dict)


@pytest.fixture()
def tmp_queries_file(tmp_path: Path) -> Path:
    """Write a queries.json with 3 entries (one duplicate) to tmp_path."""
    data = [
        {"question": "Why do I wake up at 3 AM?", "topic": "sleep"},
        {"question": "Is cracking knuckles bad?", "topic": ""},
        {"question": "  Why do I wake up at 3 AM?  ", "topic": "sleep"},  # duplicate
    ]
    path = tmp_path / "queries.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path

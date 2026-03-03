"""Tests for src.qa_site.prompt_loader."""

from pathlib import Path

from src.qa_site.prompt_loader import hash_prompt_pack, load_prompt_pack, render_input


class TestLoadPromptPack:
    def test_returns_instructions_and_template(self, tmp_prompt_pack: Path):
        instructions, template = load_prompt_pack(tmp_prompt_pack)
        assert "test assistant" in instructions
        assert "{{question}}" in template

    def test_missing_instructions_raises(self, tmp_path: Path):
        pack = tmp_path / "bad_pack"
        pack.mkdir()
        (pack / "input.txt").write_text("hi", encoding="utf-8")
        try:
            load_prompt_pack(pack)
            assert False, "should raise"
        except FileNotFoundError:
            pass

    def test_missing_input_raises(self, tmp_path: Path):
        pack = tmp_path / "bad_pack"
        pack.mkdir()
        (pack / "instructions.txt").write_text("hi", encoding="utf-8")
        try:
            load_prompt_pack(pack)
            assert False, "should raise"
        except FileNotFoundError:
            pass


class TestRenderInput:
    def test_substitutes_both_placeholders(self):
        tpl = "Topic: {{topic}}\nQ: {{question}}"
        result = render_input(tpl, question="Why?", topic="sleep")
        assert result == "Topic: sleep\nQ: Why?"

    def test_empty_topic(self):
        tpl = "Topic: {{topic}}\nQ: {{question}}"
        result = render_input(tpl, question="Why?", topic="")
        assert result == "Topic: \nQ: Why?"

    def test_no_placeholders_unchanged(self):
        tpl = "plain text"
        assert render_input(tpl, "q", "t") == "plain text"


class TestHashPromptPack:
    def test_returns_dict_of_sha256(self, tmp_prompt_pack: Path):
        hashes = hash_prompt_pack(tmp_prompt_pack)
        assert "instructions.txt" in hashes
        assert "input.txt" in hashes
        assert len(hashes["instructions.txt"]) == 64  # SHA-256 hex

    def test_deterministic(self, tmp_prompt_pack: Path):
        h1 = hash_prompt_pack(tmp_prompt_pack)
        h2 = hash_prompt_pack(tmp_prompt_pack)
        assert h1 == h2

"""Tests for src.qa_site.normalize."""

from src.qa_site.normalize import clean_for_h1, slugify


class TestSlugify:
    def test_basic(self):
        assert slugify("Why do I wake up at 3 AM?") == "why-do-i-wake-up-at-3-am"

    def test_unicode(self):
        assert slugify("Café résumé") == "cafe-resume"

    def test_long_string_truncated(self):
        long = "a " * 100
        result = slugify(long, max_length=20)
        assert len(result) <= 20

    def test_special_characters_stripped(self):
        assert slugify("Hello!!! @World#") == "hello-world"

    def test_empty_string(self):
        assert slugify("") == "untitled"

    def test_only_special_chars(self):
        assert slugify("!@#$%") == "untitled"

    def test_consecutive_hyphens_collapsed(self):
        result = slugify("a---b   c")
        assert "--" not in result


class TestCleanForH1:
    def test_adds_question_mark(self):
        assert clean_for_h1("Why do I wake up") == "Why do I wake up?"

    def test_keeps_existing_question_mark(self):
        assert clean_for_h1("Why?") == "Why?"

    def test_collapses_whitespace(self):
        assert clean_for_h1("  too   many   spaces  ") == "too many spaces?"

    def test_empty_string(self):
        assert clean_for_h1("") == ""

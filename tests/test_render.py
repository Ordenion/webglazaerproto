"""Tests for src.qa_site.render_html."""

from src.qa_site.render_html import render_page


class TestRenderPage:
    def test_contains_h1(self):
        html = render_page(h1="Test Question?", short_answer="Answer here.")
        assert "<h1>Test Question?</h1>" in html

    def test_contains_body(self):
        html = render_page(h1="Q?", short_answer="A.")
        assert "<body>" in html

    def test_inline_css(self):
        html = render_page(h1="Q?", short_answer="A.")
        assert "<style>" in html
        assert "font-family" in html

    def test_no_external_css(self):
        html = render_page(h1="Q?", short_answer="A.")
        assert "<link" not in html
        assert "stylesheet" not in html

    def test_no_nav_links(self):
        html = render_page(h1="Q?", short_answer="A.")
        assert "<nav>" not in html
        assert "index.html" not in html

    def test_markdown_rendering(self):
        html = render_page(h1="Q?", short_answer="This is **bold**.")
        assert "<strong>bold</strong>" in html

    def test_self_contained(self):
        """Page must have no href/src pointing to other files."""
        html = render_page(h1="Q?", short_answer="A.")
        assert 'href="' not in html
        assert 'src="' not in html

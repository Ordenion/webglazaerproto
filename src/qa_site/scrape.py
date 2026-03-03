"""Headless browser scraping via Playwright + BeautifulSoup."""

from __future__ import annotations

import logging

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

logger = logging.getLogger(__name__)

_MAX_CONTENT_LENGTH = 8000  # chars — keep within GPT context budget


def scrape_site(url: str, *, timeout_ms: int = 30_000) -> str:
    """Fetch *url* via headless Chromium and return cleaned text content.

    Strips scripts, styles, nav/footer elements.  Truncates to
    ~8 000 chars so the result fits comfortably in an LLM prompt.
    """
    logger.info("Scraping %s …", url)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
        # Give JS-rendered content a moment to settle
        page.wait_for_timeout(2000)
        html = page.content()
        browser.close()

    soup = BeautifulSoup(html, "lxml")

    # Remove unwanted elements
    for tag in soup(
        ["script", "style", "noscript", "svg", "iframe", "nav", "footer", "header"]
    ):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)

    # Collapse excessive blank lines
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    text = "\n".join(lines)

    if len(text) > _MAX_CONTENT_LENGTH:
        text = text[:_MAX_CONTENT_LENGTH] + "\n[…truncated]"

    logger.info("Scraped %d chars from %s", len(text), url)
    return text

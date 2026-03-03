"""Render QA responses as self-contained HTML pages (Markdown → HTML).

Each page is a standalone static file with inline CSS — no external
references, no navigation, deployable as-is.
"""

from __future__ import annotations

import markdown as md
from jinja2 import Template

# ── Inline CSS ────────────────────────────────────────────────────────────

STYLE_CSS = """\
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  line-height: 1.6;
  max-width: 42rem;
  margin: 2rem auto;
  padding: 0 1rem;
  color: #1a1a1a;
  background: #fafafa;
}
h1 { font-size: 1.5rem; margin-bottom: 1rem; }
.answer { margin-bottom: 2rem; }
.answer p { margin-bottom: 0.75rem; }
"""

# ── Jinja2 template — fully self-contained page ──────────────────────────

_PAGE_TEMPLATE = Template("""\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{ h1 }}</title>
  <style>
{{ css }}
  </style>
</head>
<body>
  <main>
    <article>
      <h1>{{ h1 }}</h1>
      <div class="answer">{{ answer_html }}</div>
    </article>
  </main>
</body>
</html>
""")


# ── Public API ───────────────────────────────────────────────────────────

def render_page(h1: str, short_answer: str) -> str:
    """Render a single self-contained QA page: Markdown *short_answer* → HTML."""
    answer_html = md.markdown(short_answer)
    return _PAGE_TEMPLATE.render(h1=h1, answer_html=answer_html, css=STYLE_CSS)

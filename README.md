# QA Site Generator

CLI pipeline that turns a list of questions into a static Q&A website.

**Flow:** `queries.json` → prompt template → OpenAI (Structured Outputs) → validated JSON → Markdown→HTML → dated run folder.

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -e ".[dev]"
cp .env.example .env          # add your OPENAI_API_KEY
python scripts/build_site.py
```

## Adding questions

Edit `data/queries.json`:

```json
[
  {"question": "Why do I wake up at 3 AM?", "topic": "sleep"},
  {"question": "Is cracking knuckles bad?", "topic": ""}
]
```

`topic` is optional — leave it as `""` if not needed.

## Choosing a prompt pack

Set `prompt_pack` in `config/runtime.json` to the folder name under `prompts/`:

```json
{
  "prompt_pack": "qa_short_v1"
}
```

Each pack has `instructions.txt` (system prompt) and `input.txt` (user message template with `{{question}}` and `{{topic}}`).

## Where results go

```
outputs/
  2026-02-27/
    run-7b1c2f9a/
      index.json         ← all answers as JSON
      run.json           ← run manifest (params, errors, cache stats)
      pages/
        why-do-i-wake-up-at-3-am.html
        is-cracking-knuckles-bad.html
```

Each page under `pages/` is fully self-contained (inline CSS, no external dependencies) and can be opened directly in a browser.

Re-running the same questions with the same config hits the cache and skips API calls.

## Configuration

All runtime parameters live in `config/runtime.json`:

| Key                | Default          | Purpose                          |
|--------------------|------------------|----------------------------------|
| `provider`         | `"openai"`       | LLM provider name                |
| `model`            | `"gpt-4o"`       | Model identifier                 |
| `temperature`      | `0.4`            | Sampling temperature             |
| `max_output_tokens`| `1024`           | Max tokens in response           |
| `prompt_pack`      | `"qa_short_v1"`  | Prompt pack folder name          |
| `output_dir`       | `"outputs"`      | Base output directory            |
| `cache_dir`        | `"cache"`        | Cache directory                  |
| `date_format`      | `"%Y-%m-%d"`     | Date format for output folders   |
| `run_id_prefix`    | `"run"`          | Prefix for run folder names      |

## Running tests

```bash
pytest tests/ -v
```

No API key required for tests.

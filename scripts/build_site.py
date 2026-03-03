"""CLI entry point — build the Q&A static site.

Usage::

    python scripts/build_site.py
    python scripts/build_site.py --config path/to/runtime.json
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv

# ── Bootstrap ─────────────────────────────────────────────────────────

def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="Build the static Q&A site from queries + LLM",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/runtime.json"),
        help="Path to runtime.json (default: config/runtime.json)",
    )
    args = parser.parse_args()

    # Logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
        datefmt="%H:%M:%S",
    )

    config_path = args.config.resolve()
    if not config_path.exists():
        logging.error("Config file not found: %s", config_path)
        sys.exit(1)

    from src.qa_site.pipeline import run  # noqa: E402 — deferred import

    run_folder = run(config_path)
    print(f"\n✔  Site built → {run_folder}")


if __name__ == "__main__":
    main()

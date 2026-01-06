from __future__ import annotations

import argparse
import json
import sys

from .config import load_config
from .logging_utils import setup_logging
from .pipeline import run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run web scraping data pipeline")
    parser.add_argument(
        "--config",
        default="config/pipeline.yaml",
        help="Path to pipeline YAML config",
    )
    parser.add_argument(
        "--log-config",
        default="config/logging.yaml",
        help="Path to logging YAML config",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    setup_logging(args.log_config)
    config = load_config(args.config)
    result = run_pipeline(config)
    print(json.dumps(result, indent=2))
    return 0 if result.get("validation", {}).get("passed", False) else 1


if __name__ == "__main__":
    raise SystemExit(main())

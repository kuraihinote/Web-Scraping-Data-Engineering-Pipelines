from __future__ import annotations

import logging
import logging.config
from pathlib import Path
from typing import Any, Dict

import yaml


def setup_logging(config_path: str | Path | None) -> None:
    if config_path is None:
        logging.basicConfig(level=logging.INFO)
        return

    path = Path(config_path)
    if not path.exists():
        logging.basicConfig(level=logging.INFO)
        return

    with path.open("r", encoding="utf-8") as handle:
        config: Dict[str, Any] = yaml.safe_load(handle) or {}

    if not config:
        logging.basicConfig(level=logging.INFO)
        return

    logging.config.dictConfig(config)

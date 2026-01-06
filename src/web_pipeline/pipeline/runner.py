from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

import pandas as pd

from ..config import resolve_path
from ..extractors import extract_api, extract_bs4, extract_selenium
from .normalization import normalize_records
from .validation import validate_data

logger = logging.getLogger(__name__)


def run_pipeline(config: Dict[str, Any]) -> Dict[str, Any]:
    root_dir = Path(config.get("_root_dir", Path.cwd()))
    sources = config.get("sources", {})
    outputs = config.get("outputs", {})

    raw_dir = resolve_path(root_dir, outputs.get("raw_dir", "data/raw"))
    processed_dir = resolve_path(root_dir, outputs.get("processed_dir", "data/processed"))
    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    all_records: list[dict] = []

    api_config = sources.get("api", {})
    if api_config.get("enabled", False):
        records = extract_api(api_config)
        _write_json(raw_dir / f"api_{timestamp}.json", records)
        all_records.extend(records)

    bs4_config = sources.get("bs4", {})
    if bs4_config.get("enabled", False):
        records = extract_bs4(bs4_config, root_dir)
        _write_json(raw_dir / f"bs4_{timestamp}.json", records)
        all_records.extend(records)

    selenium_config = sources.get("selenium", {})
    if selenium_config.get("enabled", False):
        records = extract_selenium(selenium_config, root_dir)
        _write_json(raw_dir / f"selenium_{timestamp}.json", records)
        all_records.extend(records)

    if not all_records:
        logger.warning("No records extracted from any source")

    normalized = normalize_records(all_records)
    validation_report = validate_data(normalized, config.get("validation", {}))

    _write_json(processed_dir / f"validation_{timestamp}.json", validation_report)

    formats = outputs.get("formats", ["csv"])
    _write_outputs(normalized, processed_dir, timestamp, formats)

    return {
        "record_count": int(len(normalized)),
        "validation": validation_report,
    }


def _write_json(path: Path, payload: Any) -> None:
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=True, indent=2)


def _write_outputs(df: pd.DataFrame, output_dir: Path, timestamp: str, formats: list[str]) -> None:
    for fmt in formats:
        fmt_lower = fmt.lower()
        if fmt_lower == "csv":
            df.to_csv(output_dir / f"normalized_{timestamp}.csv", index=False)
        elif fmt_lower == "parquet":
            df.to_parquet(output_dir / f"normalized_{timestamp}.parquet", index=False)
        else:
            logger.warning("Unknown output format: %s", fmt)

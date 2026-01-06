from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List

import requests

logger = logging.getLogger(__name__)


def extract_api(source_config: Dict[str, Any]) -> List[Dict[str, Any]]:
    url = source_config.get("url")
    if not url:
        logger.warning("API source missing url")
        return []

    logger.info("Fetching API data: %s", url)
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    payload = response.json()

    if isinstance(payload, dict) and "products" in payload:
        items = payload.get("products") or []
    elif isinstance(payload, list):
        items = payload
    else:
        items = []

    scraped_at = datetime.now(timezone.utc).isoformat()
    records: List[Dict[str, Any]] = []

    for item in items:
        if not isinstance(item, dict):
            continue
        records.append(
            {
                "source": "api",
                "item_id": str(item.get("id") or ""),
                "name": item.get("title") or item.get("name"),
                "category": item.get("category"),
                "price": item.get("price"),
                "rating": item.get("rating"),
                "url": item.get("thumbnail") or item.get("url"),
                "description": item.get("description"),
                "scraped_at": scraped_at,
            }
        )

    logger.info("API records extracted: %d", len(records))
    return records

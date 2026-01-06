from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


def extract_bs4(source_config: Dict[str, Any], root_dir: Path) -> List[Dict[str, Any]]:
    html_path = source_config.get("html_path")
    if not html_path:
        logger.warning("BeautifulSoup source missing html_path")
        return []

    target = (root_dir / html_path).resolve()
    if not target.exists():
        logger.warning("BeautifulSoup html_path not found: %s", target)
        return []

    logger.info("Parsing HTML with BeautifulSoup: %s", target)
    soup = BeautifulSoup(target.read_text(encoding="utf-8"), "lxml")
    cards = soup.select(".product")

    scraped_at = datetime.now(timezone.utc).isoformat()
    records: List[Dict[str, Any]] = []

    for idx, card in enumerate(cards, start=1):
        item_id = card.get("data-id") or f"static-{idx:03d}"
        name = _get_text(card, ".name")
        category = _get_text(card, ".category")
        price = _get_attr(card, ".price", "data-price") or _get_text(card, ".price")
        rating = _get_attr(card, ".rating", "data-rating") or _get_text(card, ".rating")
        url = _get_attr(card, ".link", "href")

        records.append(
            {
                "source": "bs4",
                "item_id": item_id,
                "name": name,
                "category": category,
                "price": price,
                "rating": rating,
                "url": url,
                "scraped_at": scraped_at,
            }
        )

    logger.info("BeautifulSoup records extracted: %d", len(records))
    return records


def _get_text(node, selector: str) -> str | None:
    match = node.select_one(selector)
    return match.get_text(strip=True) if match else None


def _get_attr(node, selector: str, attr: str) -> str | None:
    match = node.select_one(selector)
    return match.get(attr) if match else None

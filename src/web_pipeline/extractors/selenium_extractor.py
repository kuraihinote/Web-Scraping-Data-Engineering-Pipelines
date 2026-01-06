from __future__ import annotations

import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

logger = logging.getLogger(__name__)


def extract_selenium(source_config: Dict[str, Any], root_dir: Path) -> List[Dict[str, Any]]:
    html_path = source_config.get("html_path")
    if not html_path:
        logger.warning("Selenium source missing html_path")
        return []

    target = (root_dir / html_path).resolve()
    if not target.exists():
        logger.warning("Selenium html_path not found: %s", target)
        return []

    wait_seconds = int(source_config.get("wait_seconds", 3))
    url = target.as_uri()

    logger.info("Loading page with Selenium: %s", url)
    driver = _create_driver()
    records: List[Dict[str, Any]] = []
    scraped_at = datetime.now(timezone.utc).isoformat()

    try:
        driver.get(url)
        WebDriverWait(driver, wait_seconds).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".product"))
        )
        cards = driver.find_elements(By.CSS_SELECTOR, ".product")
        for idx, card in enumerate(cards, start=1):
            item_id = card.get_attribute("data-id") or f"dynamic-{idx:03d}"
            name = _get_text(card, ".name")
            category = _get_text(card, ".category")
            price = _get_attr(card, ".price", "data-price") or _get_text(card, ".price")
            rating = _get_attr(card, ".rating", "data-rating") or _get_text(card, ".rating")
            url_value = _get_attr(card, ".link", "href")

            records.append(
                {
                    "source": "selenium",
                    "item_id": item_id,
                    "name": name,
                    "category": category,
                    "price": price,
                    "rating": rating,
                    "url": url_value,
                    "scraped_at": scraped_at,
                }
            )
    except TimeoutException:
        logger.warning("Timed out waiting for dynamic content")
    finally:
        driver.quit()

    logger.info("Selenium records extracted: %d", len(records))
    return records


def _create_driver() -> webdriver.Chrome:
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1280,720")

    driver_path = os.environ.get("WEBDRIVER_PATH")
    if driver_path:
        service = Service(driver_path)
    else:
        service = Service(ChromeDriverManager().install())

    return webdriver.Chrome(service=service, options=options)


def _get_text(card, selector: str) -> str | None:
    try:
        return card.find_element(By.CSS_SELECTOR, selector).text.strip()
    except NoSuchElementException:
        return None


def _get_attr(card, selector: str, attr: str) -> str | None:
    try:
        return card.find_element(By.CSS_SELECTOR, selector).get_attribute(attr)
    except NoSuchElementException:
        return None

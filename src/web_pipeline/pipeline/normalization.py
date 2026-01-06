from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable, List

import numpy as np
import pandas as pd

STANDARD_COLUMNS: List[str] = [
    "source",
    "item_id",
    "name",
    "category",
    "price",
    "rating",
    "url",
    "description",
    "scraped_at",
]


def normalize_records(records: Iterable[dict]) -> pd.DataFrame:
    df = pd.DataFrame(list(records))
    for col in STANDARD_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan

    df = df[STANDARD_COLUMNS]

    df["source"] = df["source"].astype("string")
    df["item_id"] = df["item_id"].astype("string")
    df["name"] = df["name"].astype("string")
    df["category"] = df["category"].astype("string")
    df["url"] = df["url"].astype("string")
    df["description"] = df["description"].astype("string")

    df["price"] = pd.to_numeric(df["price"], errors="coerce").round(2)
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

    now = datetime.now(timezone.utc).isoformat()
    df["scraped_at"] = df["scraped_at"].fillna(now).astype("string")

    df = df.drop_duplicates(subset=["source", "item_id"], keep="last")
    return df

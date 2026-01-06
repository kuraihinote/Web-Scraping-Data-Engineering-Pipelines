from __future__ import annotations

from typing import Any, Dict

import pandas as pd


def validate_data(df: pd.DataFrame, rules: Dict[str, Any]) -> Dict[str, Any]:
    required_columns = rules.get("required_columns", [])
    price_min = rules.get("price_min", 0)
    rating_min = rules.get("rating_min", 0)
    rating_max = rules.get("rating_max", 5)
    max_null_fraction = rules.get("max_null_fraction", 0.5)

    report: Dict[str, Any] = {
        "total_rows": int(len(df)),
        "missing_required": {},
        "null_fraction": {},
        "price_out_of_range": 0,
        "rating_out_of_range": 0,
        "duplicate_rows": 0,
        "passed": True,
        "errors": [],
    }

    for col in required_columns:
        if col not in df.columns:
            report["missing_required"][col] = int(len(df))
            report["errors"].append(f"missing_column:{col}")
            report["passed"] = False
        else:
            missing_count = int(df[col].isna().sum())
            report["missing_required"][col] = missing_count
            if missing_count > 0:
                report["errors"].append(f"null_required:{col}")
                report["passed"] = False

    for col in df.columns:
        null_fraction = float(df[col].isna().mean()) if len(df) > 0 else 0.0
        report["null_fraction"][col] = round(null_fraction, 4)
        if null_fraction > max_null_fraction:
            report["errors"].append(f"high_null_fraction:{col}")
            report["passed"] = False

    if "price" in df.columns:
        price_out = df["price"].dropna() < price_min
        report["price_out_of_range"] = int(price_out.sum())
        if report["price_out_of_range"] > 0:
            report["errors"].append("price_out_of_range")
            report["passed"] = False

    if "rating" in df.columns:
        rating_series = df["rating"].dropna()
        rating_out = (rating_series < rating_min) | (rating_series > rating_max)
        report["rating_out_of_range"] = int(rating_out.sum())
        if report["rating_out_of_range"] > 0:
            report["errors"].append("rating_out_of_range")
            report["passed"] = False

    if "source" in df.columns and "item_id" in df.columns:
        duplicates = df.duplicated(subset=["source", "item_id"]).sum()
        report["duplicate_rows"] = int(duplicates)
        if duplicates > 0:
            report["errors"].append("duplicates_found")
            report["passed"] = False

    return report

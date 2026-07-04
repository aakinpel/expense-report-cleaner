"""Clean messy expense CSV exports into a tidy, categorized file."""

from __future__ import annotations

import argparse
import re

import pandas as pd

CATEGORY_RULES = {
    "groceries": ["whole foods", "trader joe", "kroger", "safeway", "aldi"],
    "transport": ["uber", "lyft", "shell", "chevron", "mta", "metro"],
    "dining": ["chipotle", "starbucks", "mcdonald", "doordash", "grubhub"],
    "subscriptions": ["netflix", "spotify", "hulu", "icloud", "youtube"],
    "shopping": ["amazon", "target", "walmart", "best buy"],
}

DATE_FORMATS = ["%m/%d/%Y", "%Y-%m-%d", "%d-%b-%Y", "%m-%d-%y"]


def parse_date(value: str) -> pd.Timestamp | None:
    for fmt in DATE_FORMATS:
        try:
            return pd.to_datetime(value, format=fmt)
        except (ValueError, TypeError):
            continue
    return pd.to_datetime(value, errors="coerce")


def normalize_merchant(name: str) -> str:
    """'AMZN Mktp US*2X4' and 'AMAZON.COM' should both read 'amazon'."""
    name = str(name).lower()
    name = re.sub(r"[*#]\S*", "", name)          # strip reference codes
    name = re.sub(r"\b(pos|debit|ach|www)\b", "", name)
    name = re.sub(r"[^a-z ]", " ", name)
    return re.sub(r"\s+", " ", name).strip()


def categorize(merchant: str) -> str:
    for category, keywords in CATEGORY_RULES.items():
        if any(k in merchant for k in keywords):
            return category
    return "other"


def clean(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [c.strip().lower() for c in out.columns]
    out["date"] = out["date"].map(parse_date)
    out["merchant"] = out["merchant"].map(normalize_merchant)
    out["amount"] = pd.to_numeric(out["amount"], errors="coerce")
    out = out.dropna(subset=["date", "amount"])
    out = out.drop_duplicates(subset=["date", "merchant", "amount"])
    out["category"] = out["merchant"].map(categorize)
    return out.sort_values("date").reset_index(drop=True)


def monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.assign(month=df["date"].dt.to_period("M"))
        .groupby(["month", "category"])["amount"]
        .sum()
        .round(2)
        .unstack(fill_value=0)
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", default="clean.csv")
    ap.add_argument("--summary", action="store_true")
    args = ap.parse_args()

    cleaned = clean(pd.read_csv(args.input))
    cleaned.to_csv(args.out, index=False)
    print(f"wrote {len(cleaned)} rows to {args.out}")
    if args.summary:
        print(monthly_summary(cleaned).to_string())

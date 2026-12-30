#!/usr/bin/env python3
"""Clean, score and rank up to 100 TikTok affiliate products from CSV.

Usage:
  python3 tools/import_csv.py input.csv --output data/products-clean.json --top 20
"""

import argparse
import csv
import json
import math
import re
from pathlib import Path

BLACKLIST = [
    "quà tặng không bán",
    "qua tang khong ban",
    "thư cảm ơn",
    "thu cam on",
    "giấy cảm ơn",
    "giay cam on",
    "móc treo tường mise",
]


def number(value, default=0.0):
    if value is None:
        return default
    text = str(value).strip().replace(".", "").replace(",", ".")
    text = re.sub(r"[^0-9.\-]", "", text)
    try:
        return float(text) if text not in {"", "-", "."} else default
    except ValueError:
        return default


def score(row):
    sales = max(0.0, row["sales_7d"])
    growth = row["growth_percent"]
    commission = row["commission_per_order"]
    price = row["price"]
    rating = row["rating"]
    video = max(0.0, min(10.0, row["video_score"]))

    sales_score = min(22.0, math.log10(sales + 1) / math.log10(50000) * 22)
    growth_score = max(0.0, min(13.0, (growth + 40) / 140 * 13))
    commission_score = min(25.0, commission / 12000 * 25)
    if 50000 <= price <= 250000:
        price_score = 10.0
    elif 30000 <= price <= 400000:
        price_score = 7.0
    elif price > 0:
        price_score = 4.0
    else:
        price_score = 0.0
    rating_score = max(0.0, min(10.0, (rating - 3.8) / 1.2 * 10))
    video_score = video * 2
    total = sales_score + growth_score + commission_score + price_score + rating_score + video_score
    return round(max(0.0, min(100.0, total)), 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--output", default="data/products-clean.json")
    parser.add_argument("--top", type=int, default=20)
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()

    rows = []
    seen = set()
    with open(args.input, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        for raw in reader:
            if len(rows) >= args.limit:
                break
            name = (raw.get("name") or raw.get("product") or "").strip()
            if not name:
                continue
            lowered = name.lower()
            if any(word in lowered for word in BLACKLIST):
                continue
            key = re.sub(r"\W+", "", lowered)
            if key in seen:
                continue
            seen.add(key)
            price = number(raw.get("price"))
            rate = number(raw.get("commission_rate") or raw.get("commission_percent"))
            row = {
                "name": name,
                "shop": (raw.get("shop") or "").strip(),
                "category": (raw.get("category") or "Khác").strip(),
                "price": price,
                "commission_rate": rate,
                "commission_per_order": round(price * rate / 100),
                "sales_7d": number(raw.get("sales_7d") or raw.get("sales7")),
                "growth_percent": number(raw.get("growth_percent") or raw.get("growth")),
                "rating": number(raw.get("rating"), 4.5),
                "video_score": number(raw.get("video_score"), 7),
                "url": (raw.get("url") or "").strip(),
            }
            row["win_score"] = score(row)
            row["decision"] = (
                "TEST NGAY" if row["win_score"] >= 80 and row["commission_per_order"] >= 5000
                else "THEO DÕI" if row["win_score"] >= 70
                else "BỎ QUA"
            )
            rows.append(row)

    rows.sort(key=lambda item: item["win_score"], reverse=True)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã xử lý {len(rows)} sản phẩm. Top {min(args.top, len(rows))}:")
    for index, row in enumerate(rows[:args.top], 1):
        print(f"{index:02d}. {row['win_score']:.1f} | {row['decision']} | {row['commission_per_order']:,.0f}đ/đơn | {row['name']}")
    print(f"Đã ghi {output}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Fetch 100 TikTok Shop Vietnam home-goods candidates from TokConnect.

Set TOKCONNECT_API_KEY in the environment. The key must never be placed in
the public HTML. Run this script from GitHub Actions, Vercel Cron, a server,
or a local scheduled task, then publish data/products-clean.json with the web.
"""

import argparse
import csv
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.tokconnect.com/v1/products/top"
DEFAULT_KEYWORDS = [
    "khăn giấy",
    "nước giặt",
    "đồ gia dụng",
    "cây lau nhà",
    "hộp đựng",
    "khăn tắm",
    "vệ sinh nhà cửa",
    "trang trí Tết",
]


def money(value):
    if value is None:
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().lower().replace("₫", "").replace("đ", "").replace("$", "")
    multiplier = 1.0
    if text.endswith("k"):
        multiplier = 1_000
        text = text[:-1]
    elif text.endswith("m"):
        multiplier = 1_000_000
        text = text[:-1]
    elif text.endswith("b"):
        multiplier = 1_000_000_000
        text = text[:-1]
    text = text.replace(".", "").replace(",", ".")
    text = re.sub(r"[^0-9.\-]", "", text)
    try:
        return float(text) * multiplier if text else 0.0
    except ValueError:
        return 0.0


def percent(value):
    return money(str(value).replace("%", "")) if value is not None else 0.0


def fetch(keyword, key, limit):
    params = {
        "keyword": keyword,
        "region": "VN",
        "window": "7d",
        "limit": str(limit),
        "affiliate": "PUBLIC_PLAN",
        "rating": ">4.4",
        "commission": "5-40",
        "sort": "units",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"X-API-Key": key, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return payload.get("data", {}).get("items", [])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/tiktok-100.csv")
    parser.add_argument("--per-keyword", type=int, default=25)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--keywords", nargs="*", default=DEFAULT_KEYWORDS)
    args = parser.parse_args()

    key = os.environ.get("TOKCONNECT_API_KEY", "").strip()
    if not key:
        print("Thiếu TOKCONNECT_API_KEY. Hãy tạo API key dữ liệu và đặt vào biến môi trường hoặc GitHub Secret.", file=sys.stderr)
        return 2

    by_id = {}
    for keyword in args.keywords:
        try:
            items = fetch(keyword, key, args.per_keyword)
        except Exception as exc:
            print(f"Cảnh báo: không lấy được từ khóa {keyword}: {exc}", file=sys.stderr)
            continue
        for item in items:
            product_id = str(item.get("id") or item.get("product_title") or "")
            if not product_id:
                continue
            creator_ratio = float(item.get("creator_conversion_ratio") or 0)
            video_score = 6 + min(4, creator_ratio * 6)
            row = {
                "name": item.get("product_title", ""),
                "shop": item.get("shop_name") or item.get("seller_name") or "",
                "category": "Đồ gia dụng",
                "price": money(item.get("min_real_price") or item.get("unit_price")),
                "commission_rate": percent(item.get("commission_rate")),
                "sales_7d": money(item.get("sale")),
                "growth_percent": percent(item.get("revenue_grouping_rate")),
                "rating": float(item.get("product_rating") or 4.5),
                "video_score": round(video_score, 1),
                "url": f"https://shop.tiktok.com/vn/pdp/{product_id}" if product_id.isdigit() else "",
            }
            old = by_id.get(product_id)
            if old is None or row["sales_7d"] > old["sales_7d"]:
                by_id[product_id] = row

    rows = sorted(by_id.values(), key=lambda row: row["sales_7d"], reverse=True)[:args.limit]
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    fields = ["name", "shop", "category", "price", "commission_rate", "sales_7d", "growth_percent", "rating", "video_score", "url"]
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Đã lấy {len(rows)} sản phẩm và ghi {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

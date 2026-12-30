#!/usr/bin/env python3
"""Bản 0 đồng: đọc 4 bảng xếp hạng công khai, mỗi bảng 50 sản phẩm.

Chạy một lần mỗi ngày trên GitHub Actions. Nguồn công khai có thể thay đổi
giao diện hoặc chặn truy cập tự động; khi đó web giữ dữ liệu gần nhất và
người dùng có thể chuyển sang API trả phí. Không dùng proxy, không vượt
CAPTCHA và không đăng nhập tài khoản TikTok.
"""

import argparse
import csv
import re
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

PAGES = [
    ("Đồ gia dụng", "https://www.shopeeanalytics.com/vn/search/tiktok?cat=Đồ gia dụng"),
    ("Đồ gia dụng", "https://www.shopeeanalytics.com/vn/search/tiktok?cat=Đồ gia dụng&sort=up"),
    ("Đồ dùng nhà bếp", "https://www.shopeeanalytics.com/vn/search/tiktok?cat=Đồ dùng nhà bếp"),
    ("Đồ dùng nhà bếp", "https://www.shopeeanalytics.com/vn/search/tiktok?cat=Đồ dùng nhà bếp&sort=up"),
]


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in {"td", "th"} and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in {"td", "th"} and self.cell is not None and self.row is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if self.row:
                self.rows.append(self.row)
            self.row = None


def vn_number(text):
    if not text:
        return 0.0
    match = re.search(r"-?\d[\d.]*", str(text).replace(",", "."))
    if not match:
        return 0.0
    try:
        return float(match.group(0).replace(".", ""))
    except ValueError:
        return 0.0


def parse_page(html, category):
    parser = TableParser()
    parser.feed(html)
    products = []
    for cells in parser.rows:
        if len(cells) < 8 or not cells[0].isdigit():
            continue
        product_text = cells[2]
        rating_match = re.search(r"đánh giá\s*([0-9]+[.,][0-9]+)", product_text, re.I)
        rating = float(rating_match.group(1).replace(",", ".")) if rating_match else 4.5
        sales7 = vn_number(cells[4])
        sales1 = vn_number(cells[3])
        multiplier_match = re.search(r"×\s*([0-9]+[.,][0-9]+)", cells[3])
        if multiplier_match:
            growth = (float(multiplier_match.group(1).replace(",", ".")) - 1) * 100
        elif sales7 > 0:
            growth = (sales1 / (sales7 / 7) - 1) * 100
        else:
            growth = 0
        price = vn_number(cells[6])
        commission_match = re.search(r"([0-9]+(?:[.,][0-9]+)?)\s*%", cells[7])
        commission = float(commission_match.group(1).replace(",", ".")) if commission_match else 0
        products.append({
            "name": product_text,
            "shop": "",
            "category": category,
            "price": price,
            "commission_rate": commission,
            "sales_7d": sales7,
            "growth_percent": round(growth, 1),
            "rating": rating,
            "video_score": 7,
            "url": "",
        })
    return products


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/tiktok-100.csv")
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()

    by_name = {}
    for category, url in PAGES:
        request = urllib.request.Request(
            urllib.parse.quote(url, safe=":/?&=-%"),
            headers={"User-Agent": "CaCaProductFilter/1.0 (personal daily ranking reader)"},
        )
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                html = response.read().decode("utf-8", errors="ignore")
        except Exception as exc:
            print(f"Cảnh báo: không đọc được {category}: {exc}")
            continue
        for product in parse_page(html, category):
            key = re.sub(r"\W+", "", product["name"].lower())[:180]
            old = by_name.get(key)
            if old is None or product["sales_7d"] > old["sales_7d"]:
                by_name[key] = product
        time.sleep(2)

    rows = sorted(by_name.values(), key=lambda row: row["sales_7d"], reverse=True)[:args.limit]
    if not rows:
        raise SystemExit("Không đọc được sản phẩm nào. Giữ nguyên dữ liệu cũ và kiểm tra lại nguồn công khai.")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    fields = ["name", "shop", "category", "price", "commission_rate", "sales_7d", "growth_percent", "rating", "video_score", "url"]
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Đã đọc và loại trùng còn {len(rows)} sản phẩm, ghi {output}")


if __name__ == "__main__":
    main()

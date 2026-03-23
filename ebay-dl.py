import argparse
import csv
import json
import re
import urllib.parse
from decimal import Decimal, InvalidOperation

import requests
from bs4 import BeautifulSoup


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}

FIELDNAMES = ["name", "price", "status", "shipping", "free_returns", "items_sold"]


def parse_money_to_cents(text):
    match = re.search(r"\$([\d,]+(?:\.\d{1,2})?)", text or "")
    if not match:
        return None
    try:
        return int(Decimal(match.group(1).replace(",", "")) * 100)
    except InvalidOperation:
        return None


def parse_items_sold(text):
    match = re.search(r"([\d,.]+)\s*([KkMm])?", text or "")
    if not match:
        return None

    value = match.group(1).replace(",", "")
    suffix = match.group(2)

    try:
        count = Decimal(value)
    except InvalidOperation:
        return None

    if suffix and suffix.lower() == "k":
        count *= 1000
    elif suffix and suffix.lower() == "m":
        count *= 1_000_000

    return int(count)


def clean_text(node):
    if node is None:
        return None
    text = node.get_text(" ", strip=True)
    return text or None


def extract_item(card):
    title_node = card.select_one(
        "div.s-item__title span[role='heading'], "
        "div.s-item__title, "
        "h3.s-item__title"
    )
    name = clean_text(title_node)
    if not name or name.lower().startswith("shop on ebay"):
        return None

    status_node = card.select_one("span.SECONDARY_INFO")
    shipping_node = card.select_one("span.s-item__shipping, span.s-item__logisticsCost")
    returns_node = card.select_one("span.s-item__free-returns")
    sold_node = card.select_one("span.s-item__hotness, span.s-item__quantitySold")
    price_node = card.select_one("span.s-item__price")

    shipping_text = clean_text(shipping_node)
    shipping = None
    if shipping_text:
        if "free" in shipping_text.lower():
            shipping = 0
        else:
            shipping = parse_money_to_cents(shipping_text)

    return {
        "name": name,
        "price": parse_money_to_cents(clean_text(price_node)),
        "status": clean_text(status_node),
        "shipping": shipping,
        "free_returns": returns_node is not None,
        "items_sold": parse_items_sold(clean_text(sold_node)),
    }


def ensure_results_page(response_text):
    lowered = response_text.lower()
    if "pardon our interruption" in lowered or "checking your browser before you access ebay" in lowered:
        raise RuntimeError(
            "eBay returned an anti-bot challenge instead of search results. "
            "Try again later or from a normal browser session/network."
        )


def fetch_items(search_term):
    encoded_term = urllib.parse.quote(search_term)
    items = []

    for page in range(1, 11):
        url = f"https://www.ebay.com/sch/i.html?_nkw={encoded_term}&_pgn={page}"
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        ensure_results_page(response.text)

        soup = BeautifulSoup(response.text, "html.parser")
        cards = soup.select("li.s-item")

        for card in cards:
            item = extract_item(card)
            if item is not None:
                items.append(item)

    return items


def write_json(filename_base, items):
    with open(f"{filename_base}.json", "w", encoding="utf-8") as handle:
        json.dump(items, handle, indent=4, ensure_ascii=False)


def write_csv(filename_base, items):
    with open(f"{filename_base}.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(items)


def main():
    parser = argparse.ArgumentParser(description="Scrape eBay search results")
    parser.add_argument("search_term", help="Search term for eBay")
    parser.add_argument("--csv", action="store_true", help="Save output as CSV instead of JSON")
    args = parser.parse_args()

    items = fetch_items(args.search_term)
    filename_base = args.search_term.replace(" ", "_")

    if args.csv:
        write_csv(filename_base, items)
    else:
        write_json(filename_base, items)


if __name__ == "__main__":
    main()

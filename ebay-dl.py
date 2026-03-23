import argparse
import requests
from bs4 import BeautifulSoup
import json
import re
import urllib.parse
import csv

def main():
    parser = argparse.ArgumentParser(description='Scrape eBay search results')
    parser.add_argument('search_term', help='Search term for eBay')
    parser.add_argument('--csv', action='store_true', help='Save output as CSV instead of JSON')
    args = parser.parse_args()

    search_term = args.search_term
    search_encoded = urllib.parse.quote(search_term)

    items = []

    for page in range(1, 11):
        url = f"https://www.ebay.com/sch/i.html?_nkw={search_encoded}&_pgn={page}"
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')

        item_divs = soup.find_all('div', class_='s-item')
        for item in item_divs:
            # Skip sponsored items or ads
            if item.get('data-view') == 'mi:1686' or 's-item--watch-at-auction' in item.get('class', []):
                continue

            # Name
            name_elem = item.find('h3', class_='s-item__title')
            name = name_elem.text.strip() if name_elem else None

            # Price
            price_elem = item.find('span', class_='s-item__price')
            price = None
            if price_elem:
                price_text = price_elem.text.strip()
                match = re.search(r'\$([\d,]+\.?\d*)', price_text)
                if match:
                    price_str = match.group(1).replace(',', '')
                    price = int(float(price_str) * 100)

            # Status
            status_elem = item.find('span', class_='SECONDARY_INFO')
            status = status_elem.text.strip() if status_elem else None

            # Shipping
            shipping_elem = item.find('span', class_='s-item__shipping')
            shipping = None
            if shipping_elem:
                ship_text = shipping_elem.text.strip()
                if 'Free' in ship_text or 'FREE' in ship_text:
                    shipping = 0
                else:
                    match = re.search(r'\$([\d,]+\.?\d*)', ship_text)
                    if match:
                        ship_str = match.group(1).replace(',', '')
                        shipping = int(float(ship_str) * 100)

            # Free returns
            returns_elem = item.find('span', class_='s-item__free-returns')
            free_returns = returns_elem is not None

            # Items sold
            sold_elem = item.find('span', class_='s-item__hotness')
            items_sold = None
            if sold_elem:
                sold_text = sold_elem.text.strip()
                match = re.search(r'(\d+)', sold_text)
                if match:
                    items_sold = int(match.group(1))

            items.append({
                'name': name,
                'price': price,
                'status': status,
                'shipping': shipping,
                'free_returns': free_returns,
                'items_sold': items_sold
            })

    filename_base = search_term.replace(' ', '_')
    if args.csv:
        with open(f"{filename_base}.csv", 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['name', 'price', 'status', 'shipping', 'free_returns', 'items_sold'])
            writer.writeheader()
            writer.writerows(items)
    else:
        with open(f"{filename_base}.json", 'w', encoding='utf-8') as f:
            json.dump(items, f, indent=4, ensure_ascii=False)

if __name__ == '__main__':
    main()
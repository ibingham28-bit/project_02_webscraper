# Project 02: eBay Web Scraper

This project contains `ebay-dl.py`, a Python scraper that uses `argparse`, `requests`, and `bs4` to download the first 10 pages of eBay search results and extract item data into structured output files. Each scraped item includes these fields when available: `name`, `price`, `status`, `shipping`, `free_returns`, and `items_sold`.

## Course Project

This repository is based on the course project lecture for the eBay scraping assignment. In that assignment, the goal is to use `argparse`, `requests`, and `bs4` to download the first 10 pages of eBay search results, extract structured item data, and save the results as JSON.

- Course project overview video: <https://www.youtube.com/watch?v=IzMv8ZnSk6c&list=PLSNWQVdrBwoYFB5ZjbfBZUYApuvNrZpGL&index=19&t=175s>

## Usage

To run the scraper and write JSON output:

```bash
python ebay-dl.py "drill press"
```

To run the scraper and write CSV output (extra credit flag):

```bash
python ebay-dl.py "drill press" --csv
```

The script will fetch the first 10 pages of eBay search results for the given term and write either `drill_press.json` or `drill_press.csv` (spaces become underscores).

## Exact Commands Used For JSON Files In This Repo

```bash
python ebay-dl.py "drill press"
python ebay-dl.py "stuffed animal"
python ebay-dl.py "claremont mckenna"
```

## Files Included

- `ebay-dl.py`
- `drill_press.json`
- `stuffed_animal.json`
- `claremont_mckenna.json`

## Example Files Generated

- `drill_press.json` and `drill_press.csv`
- `stuffed_animal.json` and `stuffed_animal.csv`
- `claremont_mckenna.json` and `claremont_mckenna.csv`

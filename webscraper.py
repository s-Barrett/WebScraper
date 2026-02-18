"""
Web Scraper — Books to Scrape
Scrapes book data from books.toscrape.com (a sandbox site built for scraping practice).
Demonstrates: pagination, data extraction, rate limiting, error handling, CSV/JSON export.
"""

import requests
from bs4 import BeautifulSoup
import csv
import json
import time
import argparse
from urllib.parse import urljoin

BASE_URL = "https://books.toscrape.com/"

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


def scrape_book_detail(url, session):
    """Scrape detailed info from an individual book page."""
    resp = session.get(url, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    description_tag = soup.select_one("#product_description ~ p")
    description = description_tag.text.strip() if description_tag else "N/A"

    table = {}
    for row in soup.select("table.table-striped tr"):
        key = row.th.text.strip()
        val = row.td.text.strip()
        table[key] = val

    category_tag = soup.select_one(".breadcrumb li:nth-child(3) a")
    category = category_tag.text.strip() if category_tag else "N/A"

    return {
        "category": category,
        "upc": table.get("UPC", "N/A"),
        "description": description,
        "availability": table.get("Availability", "N/A"),
        "num_reviews": int(table.get("Number of reviews", 0)),
    }


def scrape_catalogue(max_pages=None, include_details=False):
    """Scrape the book catalogue, optionally fetching each book's detail page."""
    session = requests.Session()
    session.headers.update({"User-Agent": "UpworkPortfolioScraper/1.0"})

    books = []
    page = 1
    url = urljoin(BASE_URL, "catalogue/page-1.html")

    while url:
        if max_pages and page > max_pages:
            break

        print(f"Scraping page {page}...")
        resp = session.get(url, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        for article in soup.select("article.product_pod"):
            title_tag = article.select_one("h3 a")
            title = title_tag["title"]
            relative_url = title_tag["href"]
            book_url = urljoin(url, relative_url)

            raw_price = article.select_one(".price_color").text.strip()
            price = raw_price.encode("ascii", "ignore").decode("ascii").strip()
            if not price.startswith("£"):
                price = "£" + price
            in_stock = bool(article.select_one(".instock"))

            rating_class = article.select_one("p.star-rating")["class"]
            rating_word = [c for c in rating_class if c != "star-rating"][0]
            rating = RATING_MAP.get(rating_word, 0)

            book = {
                "title": title,
                "price": price,
                "rating": rating,
                "in_stock": in_stock,
                "url": book_url,
            }

            if include_details:
                time.sleep(0.3)
                detail = scrape_book_detail(book_url, session)
                book.update(detail)

            books.append(book)

        next_btn = soup.select_one("li.next a")
        if next_btn:
            url = urljoin(url, next_btn["href"])
            page += 1
            time.sleep(0.5)
        else:
            url = None

    return books


def export_csv(books, filename):
    if not books:
        return
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=books[0].keys())
        writer.writeheader()
        writer.writerows(books)
    print(f"Saved {len(books)} books to {filename}")


def export_json(books, filename):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(books, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(books)} books to {filename}")


def main():
    parser = argparse.ArgumentParser(description="Scrape books.toscrape.com")
    parser.add_argument(
        "--pages", type=int, default=3, help="Max pages to scrape (default: 3, 0=all)"
    )
    parser.add_argument(
        "--details", action="store_true", help="Fetch each book's detail page too"
    )
    parser.add_argument(
        "--format",
        choices=["csv", "json", "both"],
        default="both",
        help="Output format (default: both)",
    )
    parser.add_argument(
        "--output", default="books", help="Output filename without extension"
    )
    args = parser.parse_args()

    max_pages = args.pages if args.pages > 0 else None

    print(f"Scraping books.toscrape.com (max {max_pages or 'all'} pages)...")
    if args.details:
        print("Including detail pages (slower due to rate limiting)...")

    books = scrape_catalogue(max_pages=max_pages, include_details=args.details)
    print(f"\nScraped {len(books)} books total.\n")

    if args.format in ("csv", "both"):
        export_csv(books, f"{args.output}.csv")
    if args.format in ("json", "both"):
        export_json(books, f"{args.output}.json")


if __name__ == "__main__":
    main()

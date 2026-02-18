# Web Scraper — Books to Scrape

A Python web scraper that extracts book data from [books.toscrape.com](https://books.toscrape.com/), a sandbox site designed for scraping practice.

Built as a portfolio piece demonstrating clean, production-style scraping techniques.

## Features

- **Paginated scraping** — automatically follows "next" links across the entire catalogue (1,000 books / 50 pages)
- **Detail page extraction** — optionally drills into each book for category, UPC, description, availability, and review count
- **Rate limiting** — polite 0.5 s delay between pages and 0.3 s between detail requests
- **Dual export** — outputs to CSV, JSON, or both
- **CLI interface** — configurable via command-line arguments

## Sample Output

| Title | Price | Rating | In Stock | Category |
|---|---|---|---|---|
| A Light in the Attic | £51.77 | 3 | Yes | Poetry |
| Tipping the Velvet | £53.74 | 1 | Yes | Historical Fiction |
| Sharp Objects | £47.82 | 4 | Yes | Mystery |

## Quick Start

```bash
# Clone the repo
git clone https://github.com/s-Barrett/WebScraper.git
cd WebScraper

# Create a virtual environment & install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run the scraper (default: 3 pages, CSV + JSON output)
python webscraper.py
```

## Usage

```
python webscraper.py [--pages N] [--details] [--format {csv,json,both}] [--output NAME]
```

| Flag | Default | Description |
|---|---|---|
| `--pages N` | `3` | Number of catalogue pages to scrape (0 = all 50) |
| `--details` | off | Fetch each book's detail page (slower) |
| `--format` | `both` | Output format: `csv`, `json`, or `both` |
| `--output` | `books` | Base filename (extension added automatically) |

### Examples

```bash
# Scrape all 50 pages, JSON only
python webscraper.py --pages 0 --format json

# Scrape 5 pages with full detail, custom filename
python webscraper.py --pages 5 --details --output catalogue
```

## Tech Stack

- **Python 3** — core language
- **Requests** — HTTP session handling with custom User-Agent
- **Beautiful Soup 4** — HTML parsing and CSS-selector-based extraction
- **argparse** — CLI argument parsing
- **csv / json** — standard-library data export

## Project Structure

```
WebScraper/
├── webscraper.py      # Main scraper script
├── requirements.txt   # Python dependencies
├── books.csv          # Sample output (CSV)
├── books.json         # Sample output (JSON)
└── README.md
```

## License

MIT

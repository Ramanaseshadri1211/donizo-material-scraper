
# Donizo Material Scraper

## How to run
```bash
pip install httpx selectolax pyyaml tenacity
python scraper.py --site leroymerlin --out data/materials.json --min 100
```

## Output format
Each product includes:
- name
- category
- price
- currency
- url
- brand
- unit
- image
- supplier
- timestamp

## Pagination
Pagination is handled via `{page}` placeholder in `scraper_config.yaml`.

## Notes
- This is a simple JSON-LD-based scraper.
- Can be extended for infinite scroll using Selenium or Playwright.

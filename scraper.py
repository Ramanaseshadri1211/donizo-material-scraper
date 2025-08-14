
import httpx
import yaml
import json
from datetime import datetime
from selectolax.parser import HTMLParser
from tenacity import retry, stop_after_attempt, wait_fixed
import argparse
import os

@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def fetch(url):
    headers = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
    r = httpx.get(url, headers=headers, timeout=10)
    r.raise_for_status()
    return r.text

def parse_ld_json(html):
    parser = HTMLParser(html)
    scripts = parser.css('script[type="application/ld+json"]')
    items = []
    for s in scripts:
        try:
            data = json.loads(s.text())
            if isinstance(data, dict) and data.get("@type") == "Product":
                items.append(data)
            elif isinstance(data, list):
                for d in data:
                    if isinstance(d, dict) and d.get("@type") == "Product":
                        items.append(d)
        except json.JSONDecodeError:
            continue
    return items

def scrape_category(base_url, category_name, max_pages=5):
    results = []
    for page in range(1, max_pages+1):
        url = base_url.format(page=page)
        html = fetch(url)
        products = parse_ld_json(html)
        for p in products:
            results.append({
                "name": p.get("name"),
                "category": category_name,
                "price": p.get("offers", {}).get("price"),
                "currency": p.get("offers", {}).get("priceCurrency"),
                "url": p.get("url"),
                "brand": p.get("brand", {}).get("name") if isinstance(p.get("brand"), dict) else p.get("brand"),
                "unit": p.get("unitText") if "unitText" in p else None,
                "image": p.get("image"),
                "supplier": base_url.split('/')[2],
                "timestamp": datetime.utcnow().isoformat()
            })
    return results

def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=str, required=True)
    parser.add_argument("--out", type=str, required=True)
    parser.add_argument("--min", type=int, default=100)
    args = parser.parse_args()

    cfg = load_config(os.path.join("config", "scraper_config.yaml"))
    if args.site not in cfg:
        raise ValueError(f"Site '{args.site}' not found in config")

    all_results = []
    for cat, url in cfg[args.site].items():
        res = scrape_category(url, cat)
        all_results.extend(res)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print(f"Scraped {len(all_results)} items for site {args.site}")

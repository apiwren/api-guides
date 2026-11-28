"""Analyze an eBay seller: feedback, best-selling listings and price points.

Uses the eBay Data API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/ebay-data-api-search-item-details-seller
"""
import os, sys, time
from statistics import median
import requests

HOST = "ebay-data-api-search-item-details-seller.p.rapidapi.com"
HEADERS = {"X-RapidAPI-Key": os.environ["RAPIDAPI_KEY"], "X-RapidAPI-Host": HOST}


def get(path, **params):
    """GET one endpoint. Retries rate limits (429) and server errors (5xx)."""
    for attempt in range(4):
        r = requests.get(f"https://{HOST}{path}", headers=HEADERS, params=params, timeout=90)
        retry = r.status_code == 429 or r.status_code in range(500, 600)
        if retry and attempt != 3:
            time.sleep(float(r.headers.get("Retry-After") or 2 ** (attempt + 1)))
            continue
        if not r.ok:
            sys.exit(f"HTTP {r.status_code}: {r.text[:300]}")
        body = r.json()
        if isinstance(body, dict) and body.get("success") is False:
            sys.exit(f"API error: {body.get('error')}")
        return body


def seller(name, country="US"):
    profile = get("/seller-profile", seller=name, country=country)["data"]
    items = get("/seller-items", seller=name, country=country, page_size=120)["data"]
    return profile, items


def main(name):
    p, page = seller(name)
    items = page["items"]
    r = p["detailed_ratings"] or {}
    print(f"{p['seller']}  member since {p['member_since']}  {p['location']}")
    print(f"feedback {p['feedback_score']:,}  positive {p['percent_positive']}%  "
          f"ratings: " + ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in r.items()))
    prices = [i["price"] for i in items if i["price"]]
    print(f"{page['total_results']} active listings, {len(items)} read, median price {median(prices):.2f}")
    ranked = sorted(items, key=lambda i: i["quantity_sold"] or 0, reverse=True)[:8]
    print("\nbest sellers (units sold on the listing, price x units = gross):")
    for i in ranked:
        sold = i["quantity_sold"] or 0
        print(f"  {sold:6,} sold  {i['price']:8.2f}  gross {sold * i['price']:11,.0f}  {i['title'][:50]}")


if __name__ == "__main__":
    main(sys.argv[1] if sys.argv[1:] else "officialnoco")

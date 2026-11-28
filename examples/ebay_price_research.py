"""Research the going price of an item on eBay, new vs used, with sales counts.

Uses the eBay Data API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/ebay-data-api-search-item-details-seller
"""
import os, sys, time
from statistics import median, quantiles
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


def listings(query, condition, country="US"):
    data = get("/search", query=query, condition=condition, country=country,
               buying_format="buy_it_now", page_size=60)["data"]
    return data["total_results"], [i for i in data["items"] if not i["is_sponsored"] and i["price"]]


def landed(item):
    return round(item["price"] + (item["shipping"] or 0), 2)


def summary(query, condition):
    total, items = listings(query, condition)
    if not items:
        print(f"{condition.upper()}: no listings found")
        return
    prices = sorted(landed(i) for i in items)
    q1, mid, q3 = quantiles(prices, n=4) if len(prices) != 1 else (prices[0],) * 3
    sold = sum(i["quantity_sold"] or 0 for i in items)
    best = max(items, key=lambda i: i["quantity_sold"] or 0)
    print(f"{condition.upper()}: {total:,} listings on eBay, {len(items)} sampled")
    print(f"  price with shipping: low {prices[0]:.2f}  25% {q1:.2f}  median {mid:.2f}  "
          f"75% {q3:.2f}  high {prices[-1]:.2f} {items[0]['currency']}")
    print(f"  units sold across the sample: {sold:,}")
    print(f"  top seller listing: {best['quantity_sold']} sold at {landed(best):.2f}  {best['title'][:55]}")


def main(query):
    print(f"eBay price research: {query}")
    for condition in ("new", "used"):
        summary(query, condition)


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "nintendo switch oled")

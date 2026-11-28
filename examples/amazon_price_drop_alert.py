"""Alert when Amazon products drop in price or hit your target price.

Uses the Amazon Data API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/amazon-data-api-search-product-reviews-best-sellers
"""
import json, os, sys, time
import requests

HOST = "amazon-data-api-search-product-reviews-best-sellers.p.rapidapi.com"
STATE = "amazon_prices.json"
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


# ASIN, marketplace, alert when the price is at or below this target
WATCHLIST = [
    ("B088NRLMPV", "US", 9.00),
    ("B0BSHF7WHW", "US", 199.00),
    ("B07FZ8S74R", "GB", 40.00),
]


def check(asin, country, target, last):
    d = get("/product-details", asin=asin, country=country)["data"]
    price = d["price"]
    if price is None:
        return None, f"{asin}  unavailable ({d['availability']})  {d['title'][:50]}"
    flags = []
    if last is not None and price != last and price == min(price, last):
        flags.append(f"DROP from {last}")
    if price == min(price, target):
        flags.append(f"TARGET {target} reached")
    line = f"{asin}  {price:8.2f} {d['currency']}  {', '.join(flags) or 'no alert'}  {d['title'][:50]}"
    return price, line


def main():
    try:
        state = json.load(open(STATE))
    except FileNotFoundError:
        state = {}
    for asin, country, target in WATCHLIST:
        key = f"{country}:{asin}"
        price, line = check(asin, country, target, state.get(key))
        print(line)
        if price is not None:
            state[key] = price
    json.dump(state, open(STATE, "w"), indent=2)


if __name__ == "__main__":
    main()

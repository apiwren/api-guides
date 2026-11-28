"""Track Etsy listing prices, sales and favorites between runs.

Uses the Etsy Data API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews
"""
import json, os, sys, time
import requests

HOST = "etsy-data-api-search-listings-shops-reviews.p.rapidapi.com"
STATE = "etsy_prices.json"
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


def snapshot(listing_id):
    d = get("/listing-details", listing_id=listing_id)["data"]
    return {
        "title": d["title"],
        "price": d["price"],
        "original_price": d["original_price"],
        "quantity": d["quantity_available"],
        "favorites": d["favorites"],
        "reviews": d["review_count"],
    }


def changes(old, new):
    notes = []
    if old["price"] != new["price"]:
        word = "DROP" if new["price"] == min(old["price"], new["price"]) else "RISE"
        notes.append(f"{word} {old['price']} to {new['price']}")
    for field in ("favorites", "reviews", "quantity"):
        diff = (new[field] or 0) - (old[field] or 0)
        if diff:
            notes.append(f"{field} {diff:+d}")
    return ", ".join(notes) or "no change"


def main(listing_ids):
    try:
        before = json.load(open(STATE))
    except FileNotFoundError:
        before = {}
    for lid in listing_ids:
        now = snapshot(lid)
        sale = f" (was {now['original_price']})" if now["original_price"] else ""
        print(f"{lid}  ${now['price']}{sale}  {now['favorites']} favorites  "
              f"{now['reviews']} reviews  {now['quantity']} in stock")
        print(f"    {now['title'][:70]}")
        old = before.get(lid)
        print("    " + (changes(old, now) if old else "first run: baseline saved"))
        before[lid] = now
    json.dump(before, open(STATE, "w"), indent=2)


if __name__ == "__main__":
    main(sys.argv[1:] or ["1055314467"])

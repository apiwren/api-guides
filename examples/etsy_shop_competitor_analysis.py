"""Compare Etsy shops side by side: sales, reviews, prices and discounts.

Uses the Etsy Data API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews
"""
import os, sys, time
from datetime import date
from statistics import median
import requests

HOST = "etsy-data-api-search-listings-shops-reviews.p.rapidapi.com"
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


def profile(shop):
    s = get("/shop-details", shop=shop)["data"]
    listings = get("/shop-listings", shop=shop, page=1)["data"]["listings"]
    prices = [x["price"] for x in listings if x["price"]]
    on_sale = [x for x in listings if x["discount_percent"]]
    years = max(date.today().year - (s["on_etsy_since"] or date.today().year), 1)
    return {
        "shop": s["name"],
        "location": s["location"],
        "since": s["on_etsy_since"],
        "sales": s["sales"],
        "sales_per_year": round((s["sales"] or 0) / years),
        "rating": s["rating"],
        "reviews": s["review_count"],
        "admirers": s["admirers"],
        "active": s["active_listings"],
        "median_price": median(prices) if prices else None,
        "on_sale": f"{len(on_sale)}/{len(listings)}",
        "bestsellers": sum(1 for x in listings if x["is_bestseller"]),
    }


def main(shops):
    rows = [profile(s) for s in shops]
    for field in rows[0]:
        print(field.ljust(15) + "".join(str(r[field]).ljust(22) for r in rows))


if __name__ == "__main__":
    main(sys.argv[1:] or ["AbbyLimworkshop", "PotterybyTeresa"])

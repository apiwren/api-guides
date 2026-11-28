"""Score Etsy niches: competition, bestseller share, prices and discounts.

Uses the Etsy Data API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews
"""
import os, sys, time
from collections import Counter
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


def score(keyword):
    page = get("/search", query=keyword)["data"]
    items = [x for x in page["listings"] if not x["is_ad"]]
    prices = [x["price"] for x in items if x["price"]]
    hot = [x for x in items if x["is_bestseller"] or x["badge"]]
    shops = Counter(x["shop_name"] for x in items if x["shop_name"])
    return {
        "keyword": keyword,
        "results": page["total_results"],
        "organic": len(items),
        "hot": len(hot),
        "hot_share": len(hot) / max(len(items), 1),
        "median": median(prices) if prices else 0,
        "on_sale": sum(1 for x in items if x["discount_percent"]) / max(len(items), 1),
        "top_shop": shops.most_common(1)[0] if shops else ("-", 0),
    }


def main(keywords):
    rows = sorted((score(k) for k in keywords), key=lambda r: r["hot_share"], reverse=True)
    print("keyword".ljust(26) + "results".rjust(9) + "  hot  share   median  on sale  top shop")
    for r in rows:
        shop, n = r["top_shop"]
        print(r["keyword"][:25].ljust(26) + f"{r['results']:9,}" + f"{r['hot']:5}"
              + f"{r['hot_share']:7.0%}" + f"{r['median']:9.2f}" + f"{r['on_sale']:9.0%}  {shop} ({n})")
    print("hot = organic listings marked Bestseller or with an Etsy badge such as Popular now")


if __name__ == "__main__":
    main(sys.argv[1:] or ["dog bandana", "personalized mug", "crochet pattern"])

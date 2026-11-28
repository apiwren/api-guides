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
    best = [x for x in items if x["is_bestseller"]]
    badges = Counter(x["badge"] for x in items if x["badge"])
    return {
        "keyword": keyword,
        "results": page["total_results"],
        "organic": len(items),
        "best": len(best),
        "best_share": len(best) / max(len(items), 1),
        "badge": badges.most_common(1)[0] if badges else ("-", 0),
        "median": median(prices) if prices else 0,
        "on_sale": sum(1 for x in items if x["discount_percent"]) / max(len(items), 1),
    }


def main(keywords):
    rows = sorted((score(k) for k in keywords), key=lambda r: r["best_share"], reverse=True)
    print("keyword".ljust(20) + "results".rjust(10) + "  organic  bestseller   median  on sale  top badge")
    for r in rows:
        badge, n = r["badge"]
        print(r["keyword"][:19].ljust(20) + f"{r['results']:10,}" + f"{r['organic']:9}"
              + f"{r['best']:6} ({r['best_share']:4.0%})" + f"{r['median']:9.2f}" + f"{r['on_sale']:9.0%}  {badge} ({n})")


if __name__ == "__main__":
    main(sys.argv[1:] or ["dog bandana", "personalized mug", "crochet pattern"])

---
title: Find trending Etsy niches with Python
description: Score Etsy niche keywords by competition, bestseller share, median price and discounts with a short Python script and the Etsy Data API search endpoint.
image: /assets/etsy-data-api.png
---

# Find trending Etsy niches with Python

In this tutorial you will build a niche finder for Etsy sellers. For each keyword it reads a full Etsy search page and reports how many results compete for it, how many listings Etsy marks as Bestseller or Popular now, the median price, how many are on sale and which shop shows up most. It uses the [Etsy Data API](https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews) and about 50 lines of Python.

**What you need:** Python 3.8+, `pip install requests`, and a free RapidAPI key.

## 1. Subscribe to the free plan

1. Open the [Etsy Data API on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews) and subscribe to the free **Basic** plan (50 requests a month; a `/search` call counts as 2).
2. Copy your `X-RapidAPI-Key` and export it:

```bash
export RAPIDAPI_KEY=your_key
```

## 2. A small helper to call the API

The helper sends your key, retries rate limits (HTTP 429) and server errors (5xx) with a growing wait, and stops with the API's error message on anything else.

```python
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
```

## 3. Score one keyword

`/search` takes a `query` and returns the whole Etsy results page (about 55 listings) with `total_results`. Each listing has `is_ad`, `is_bestseller`, `badge`, `price` and `discount_percent`. We drop ads so paid placements do not skew the numbers.

```python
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
```

## 4. Rank the keywords

Keywords are sorted by the share of organic listings that are hot (Bestseller or an Etsy badge). A high share with fewer total results is a niche worth a closer look.

```python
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
```

## 5. Run it

```bash
python etsy_niche_finder.py "dog bandana" "personalized mug" "crochet pattern"
```

Real output from a run on OUTPUT_PENDING:

```text
OUTPUT_PENDING
```

The complete script is in [examples/etsy_niche_finder.py](https://github.com/apiwren/api-guides/blob/main/examples/etsy_niche_finder.py).

## Tips

- Each `/search` call counts as 2 requests on RapidAPI, so the free plan covers about 25 keywords a month.
- Pass `sort=newest` to `/search` to see what new listings in a niche cost.
- Drill into a winning keyword with `/category-listings` or the shops behind it with `/shop-details`.

## Next steps

- [Etsy Data API on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews): all endpoints, plans and the live playground.
- [Etsy Data API overview](etsy-data-api.md) and more tutorials.
- Questions? Email [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com).

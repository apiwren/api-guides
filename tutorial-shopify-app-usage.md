---
title: Find which Shopify apps a niche uses with Python
description: See which Shopify apps stores in a niche install and how that compares with all of Shopify, using Python and the Shopify Stores API on RapidAPI.
image: /assets/shopify-stores-api.png
---

# Find which Shopify apps a niche uses with Python

In this tutorial you will build a market research script for Shopify app developers and agencies. It reads live US stores in an industry, counts the apps they have installed, and prints each app's share in that niche next to its install count across all of Shopify. It uses the [Shopify Stores API](https://rapidapi.com/apiwren-apiwren-default/api/shopify-stores-api-search-apps-leads-contacts) and about 45 lines of Python.

**What you need:** Python 3.8+, `pip install requests`, and a free RapidAPI key.

## 1. Subscribe to the free plan

1. Open the [Shopify Stores API on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/shopify-stores-api-search-apps-leads-contacts) and subscribe to the free **Basic** plan (50 requests a month).
2. Copy your `X-RapidAPI-Key` and export it:

```bash
export RAPIDAPI_KEY=your_key
```

## 2. A small helper to call the API

The helper sends your key, retries rate limits (HTTP 429) and server errors (5xx) with a growing wait, and stops with the API's error message on anything else.

```python
"""See which Shopify apps stores in a niche install, compared with all of Shopify.

Uses the Shopify Stores API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/shopify-stores-api-search-apps-leads-contacts
"""
import os, sys, time
from collections import Counter
import requests

HOST = "shopify-stores-api-search-apps-leads-contacts.p.rapidapi.com"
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

## 3. Count apps in a niche

`/stores` with an `industry` filter returns stores with their `apps` list. We count apps over two pages (100 stores).

```python
def niche_apps(industry, country="US", pages=2):
    counts, n, cursor = Counter(), 0, None
    for _ in range(pages):
        body = get("/stores", industry=industry, country=country, status="alive",
                   **({"cursor": cursor} if cursor else {}))
        for s in body["data"]:
            n += 1
            counts.update(s["apps"] or [])
        cursor = body.get("next_cursor")
        if not cursor:
            break
    return n, counts
```

## 4. Compare with all of Shopify

`/apps` returns every app name with the number of live stores using it, so you can tell niche favorites from apps that are everywhere.

```python
def main(industry):
    overall = {a["name"]: a["stores"] for a in get("/apps")["data"]}
    n, counts = niche_apps(industry)
    print(f"{industry}: apps found on {n} live US stores")
    print("app".ljust(44) + "niche share   stores on all Shopify")
    for app, c in counts.most_common(15):
        print(f"{app[:43].ljust(44)}{c / n:10.0%}   {overall.get(app, 0):12,}")


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "Beauty & Fitness")
```

## 5. Run it

```bash
python shopify_app_usage.py "Beauty & Fitness"
```

Real output from a run on OUTPUT_PENDING:

```text
OUTPUT_PENDING
```

The complete script is in [examples/shopify_app_usage.py](https://github.com/apiwren/api-guides/blob/main/examples/shopify_app_usage.py).

## Tips

- Read the industry values from a store record (`industry` field), then reuse them here.
- An app with a high niche share but a modest global count is a niche favorite worth studying.
- Three requests per run: one `/apps` call and two pages of stores.

## Next steps

- [Shopify Stores API on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/shopify-stores-api-search-apps-leads-contacts): all endpoints, plans and the live playground.
- [Shopify Stores API overview](shopify-stores-api.md) and more tutorials.
- Questions? Email [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com).

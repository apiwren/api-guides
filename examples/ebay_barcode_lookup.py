"""Look up books and products on eBay by ISBN, UPC or EAN and find the best price.

Uses the eBay Data API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/ebay-data-api-search-item-details-seller
"""
import csv, os, sys, time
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


def lookup(code, country="US"):
    data = get("/product-lookup", code=code, country=country)["data"]
    items = [i for i in data["items"] if i["price"]]
    for i in items:
        i["landed"] = round(i["price"] + (i["shipping"] or 0), 2)
    return data["total_results"], sorted(items, key=lambda i: i["landed"])


def main(codes, out="ebay_barcodes.csv"):
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["code", "listings", "cheapest", "median", "condition", "title", "url"])
        for code in codes:
            total, items = lookup(code)
            if not items:
                print(f"{code}: no listings")
                continue
            low, mid = items[0], median(i["landed"] for i in items)
            print(f"{code}: {total} listings  cheapest {low['landed']:.2f} ({low['condition']})  "
                  f"median {mid:.2f}  {low['title'][:45]}")
            w.writerow([code, total, low["landed"], mid, low["condition"], low["title"], low["url"]])
    print(f"saved {out}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["9780735211292", "9780593135204", "045496596439"])

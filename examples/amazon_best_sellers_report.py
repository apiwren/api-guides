"""Find product opportunities in an Amazon Best Sellers or New Releases list.

Uses the Amazon Data API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/amazon-data-api-search-product-reviews-best-sellers
"""
import os, sys, time
from statistics import median
import requests

HOST = "amazon-data-api-search-product-reviews-best-sellers.p.rapidapi.com"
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


def best_sellers(category, list_type="bestsellers", country="US"):
    return get("/best-sellers", category=category, type=list_type, country=country)["data"]


def main(category, list_type="bestsellers"):
    data = best_sellers(category, list_type)
    items = data["items"]
    prices = [i["price"] for i in items if i["price"]]
    ratings = [i["total_ratings"] for i in items if i["total_ratings"]]
    print(f"{data['title']}: {len(items)} products")
    print(f"median price {median(prices):.2f}  median ratings count {median(ratings):,.0f}")
    # Few ratings and a high rank: the product sells well without many reviews yet.
    newcomers = sorted((i for i in items if i["total_ratings"] is not None),
                       key=lambda i: i["total_ratings"])[:5]
    print("\nwell ranked with the fewest ratings (easier to compete with):")
    for i in newcomers:
        print(f"  #{i['rank']:3}  {i['total_ratings']:7,} ratings  {i['rating']}*  "
              f"{i['price'] or 0:.2f} {i['currency']}  {(i['title'] or '')[:55]}")
    print("\nsubcategories to drill into: " + ", ".join(s["name"] for s in data["subcategories"][:8]))


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["kitchen"]))

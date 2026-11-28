"""Monitor every seller's offer on an Amazon product: lowest price, FBA, Prime.

Uses the Amazon Data API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/amazon-data-api-search-product-reviews-best-sellers
"""
import os, sys, time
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


def offers(asin, country="US", condition="new"):
    return get("/product-offers", asin=asin, country=country, condition=condition)["data"]


def main(asin, country="US"):
    data = offers(asin, country)
    rows = [o for o in data["offers"] if o["price"] is not None]
    rows.sort(key=lambda o: o["price"])
    print(f"{asin} ({country}): {data['total_offers']} offers, showing {len(rows)} new")
    for o in rows:
        s = o["seller"]
        tags = [t for t, on in (("AMAZON", o["is_sold_by_amazon"]), ("FBA", o["is_fulfilled_by_amazon"]),
                                ("PRIME", o["is_prime"]), ("BUY BOX", o["is_pinned"])) if on]
        rating = f"{s['positive_percent']}% of {s['ratings_count']}" if s["ratings_count"] else "new seller"
        print(f"  {o['price']:8.2f} {o['currency']}  {(s['name'] or '?')[:28].ljust(28)}  "
              f"{rating.ljust(18)}  {' '.join(tags)}")
    if rows:
        spread = rows[-1]["price"] - rows[0]["price"]
        print(f"lowest {rows[0]['price']:.2f}, highest {rows[-1]['price']:.2f}, spread {spread:.2f}")


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["B088NRLMPV"]))

"""Build a CSV list of Shopify store leads filtered by country, niche, app and revenue.

Uses the Shopify Stores API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/shopify-stores-api-search-apps-leads-contacts
"""
import csv, os, sys, time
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


FILTERS = {"country": "US", "industry": "Apparel & Accessories", "app": "Klaviyo: Email Marketing & SMS",
           "revenue": "25k_100k", "status": "alive"}


def stores(pages=2, **filters):
    cursor = None
    for _ in range(pages):
        body = get("/stores", **filters, **({"cursor": cursor} if cursor else {}))
        yield from body["data"]
        cursor = body.get("next_cursor")
        if not cursor:
            break


COLUMNS = ["domain", "store_name", "niche", "revenue", "search_traffic", "theme", "apps_count",
           "store_score", "created_at"]


def main(out="shopify_leads.csv"):
    rows = list(stores(**FILTERS))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"saved {len(rows)} stores to {out}")
    for r in sorted(rows, key=lambda r: r["search_traffic"] or 0, reverse=True)[:8]:
        print(f"  {r['domain'][:30].ljust(30)} {str(r['search_traffic']).rjust(8)} visits  "
              f"{r['revenue']}  {r['niche'] or '-'}")
    contacts = get("/contacts", **FILTERS, has_email="true")
    print(f"\ncontacts endpoint: {len(contacts['data'])} records, sample={contacts.get('sample', False)}")
    for c in contacts["data"][:3]:
        print(f"  {c['domain']}: {', '.join(e['email'] for e in c['emails'])}")


if __name__ == "__main__":
    main()

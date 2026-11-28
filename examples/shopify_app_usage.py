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


def main(industry):
    overall = {a["name"]: a["stores"] for a in get("/apps")["data"]}
    n, counts = niche_apps(industry)
    if not n:
        sys.exit(f"no stores for industry {industry!r}: copy the exact value from a store record")
    print(f"{industry}: apps found on {n} live US stores")
    print("app".ljust(44) + "niche share   stores on all Shopify")
    for app, c in counts.most_common(15):
        print(f"{app[:43].ljust(44)}{c / n:10.0%}   {overall.get(app, 0):12,}")


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "Business & Industrial")

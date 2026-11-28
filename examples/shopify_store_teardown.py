"""Tear down competitor Shopify stores: theme, apps, pixels, revenue and traffic.

Uses the Shopify Stores API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/shopify-stores-api-search-apps-leads-contacts
"""
import os, sys, time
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


def teardown(domain):
    s = get(f"/stores/{domain}")["data"]
    print(f"{s['store_name']} ({s['domain']})  status: {s['status']}")
    print(f"  niche:     {s['industry']} / {s['niche']}  country {s['country']}  since {s['created_at']}")
    print(f"  theme:     {s['theme']} {s['theme_version'] or ''} ({s['theme_pricing'] or 'pricing unknown'})")
    print(f"  revenue:   {s['revenue']}  search traffic {s['search_traffic']} ({s['search_traffic_month']})")
    print(f"  scores:    store {s['store_score']}  SEO {s['seo_score']}")
    print(f"  pixels:    {', '.join(s['ad_pixels'] or []) or 'none'}")
    print(f"  apps ({s['apps_count']}): {', '.join(s['apps'] or [])}")
    if s["plus_clue"]:
        print(f"  Shopify Plus signal: {s['plus_clue']}")
    print(f"  SEO notes: {s['seo_issues'] or 'none'}")


if __name__ == "__main__":
    for domain in sys.argv[1:] or ["arka.com", "walkerrose.com"]:
        teardown(domain)
        print()

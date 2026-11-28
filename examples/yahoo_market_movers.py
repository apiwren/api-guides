"""Print today's top stock gainers, losers and most active names.

Uses Yahoo Finance Turbo on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/yahoo-finance-turbo
"""
import os, sys, time
import requests

HOST = "yahoo-finance-turbo.p.rapidapi.com"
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


def screener(scr_id, count=8):
    body = get("/screeners/get-symbols-by-predefined", scrIds=scr_id, count=count, region="US")
    return body["finance"]["result"][0]["quotes"]


def main():
    for scr_id, title in (("day_gainers", "Top gainers"), ("day_losers", "Top losers"),
                          ("most_actives", "Most active")):
        print(title)
        for q in screener(scr_id):
            print(f"  {q['symbol'].ljust(6)} {q['regularMarketPrice']:9.2f} "
                  f"{q['regularMarketChangePercent']:+7.2f}%  vol {q['regularMarketVolume']:13,}  "
                  f"{q.get('shortName', '')[:30]}")
        print()


if __name__ == "__main__":
    main()

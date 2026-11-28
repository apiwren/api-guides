"""Track a stock portfolio: live value, day change and profit against cost.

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


# symbol: (shares, average cost per share)
HOLDINGS = {"AAPL": (10, 150.00), "MSFT": (5, 310.00), "NVDA": (20, 45.00), "KO": (30, 58.00), "VOO": (4, 410.00)}


def quotes(symbols):
    body = get("/market/v2/get-quotes", symbols=",".join(symbols), region="US")
    return {q["symbol"]: q for q in body["quoteResponse"]["result"]}


def main():
    q = quotes(HOLDINGS)
    total = cost = day = 0.0
    print("symbol    shares     price     value    day chg    profit")
    for sym, (shares, avg) in HOLDINGS.items():
        price = q[sym]["regularMarketPrice"]
        value, basis = price * shares, avg * shares
        change = (q[sym].get("regularMarketChange") or 0) * shares
        total, cost, day = total + value, cost + basis, day + change
        print(f"{sym.ljust(8)}{shares:8}{price:10.2f}{value:10,.0f}{change:+11,.0f}"
              f"{value - basis:+10,.0f} ({(value - basis) / basis:+.0%})")
    print(f"TOTAL{total:31,.0f}{day:+11,.0f}{total - cost:+10,.0f} ({(total - cost) / cost:+.0%})")


if __name__ == "__main__":
    main()

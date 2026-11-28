"""Screen a watchlist for dividend stocks by yield, payout ratio and valuation.

Uses Yahoo Finance Turbo on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/yahoo-finance-turbo
"""
import os, sys, time
from datetime import datetime, timezone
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


WATCHLIST = ["KO", "PEP", "JNJ", "PG", "XOM", "CVX", "VZ", "T", "MO", "PFE",
             "IBM", "MMM", "O", "ABBV", "HD", "MCD", "KMB", "CSCO", "TXN", "WMT"]
MIN_YIELD, MAX_PAYOUT = 0.025, 0.80


def quotes(symbols):
    body = get("/market/v2/get-quotes", symbols=",".join(symbols), region="US")
    return body["quoteResponse"]["result"]


def row(q):
    d = q["quoteSummary"]["summaryDetail"]
    raw = lambda k: (d.get(k) or {}).get("raw") if isinstance(d.get(k), dict) else d.get(k)
    ex = raw("exDividendDate")
    return {"symbol": q["symbol"], "name": q.get("shortName", ""), "price": q["regularMarketPrice"],
            "yield": raw("dividendYield") or 0, "payout": raw("payoutRatio") or 0, "pe": raw("trailingPE"),
            "ex_date": datetime.fromtimestamp(ex, timezone.utc).date() if ex else None}


def main():
    rows = [row(q) for q in quotes(WATCHLIST)]
    keep = [r for r in rows if r["yield"] == max(r["yield"], MIN_YIELD) and r["payout"] == min(r["payout"], MAX_PAYOUT)]
    keep.sort(key=lambda r: r["yield"], reverse=True)
    print(f"{len(keep)} of {len(rows)} pass: yield at least {MIN_YIELD:.1%}, payout at most {MAX_PAYOUT:.0%}")
    print("symbol   yield  payout     P/E    price  ex-dividend  name")
    for r in keep:
        pe = f"{r['pe']:7.1f}" if r["pe"] else "      -"
        print(f"{r['symbol'].ljust(7)}{r['yield']:6.2%}{r['payout']:8.0%} {pe}{r['price']:9.2f}  "
              f"{str(r['ex_date']).ljust(11)}  {r['name'][:28]}")


if __name__ == "__main__":
    main()

---
title: Build a daily stock market movers report in Python
description: Print today's top stock gainers, losers and most active names with price, percent change and volume, using Python and Yahoo Finance Turbo.
image: /assets/yahoo-finance-turbo.png
---

# Build a daily stock market movers report in Python

In this tutorial you will build a daily market report with the top gainers, top losers and most active US stocks: price, percent change and volume. It uses [Yahoo Finance Turbo](https://rapidapi.com/apiwren-apiwren-default/api/yahoo-finance-turbo) and about 35 lines of Python. Not investment advice.

**What you need:** Python 3.8+, `pip install requests`, and a free RapidAPI key.

## 1. Subscribe to the free plan

1. Open the [Yahoo Finance Turbo on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/yahoo-finance-turbo) and subscribe to the free **Basic** plan (500 requests a month).
2. Copy your `X-RapidAPI-Key` and export it:

```bash
export RAPIDAPI_KEY=your_key
```

## 2. A small helper to call the API

The helper sends your key, retries rate limits (HTTP 429) and server errors (5xx) with a growing wait, and stops with the API's error message on anything else.

```python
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
```

## 3. Read a predefined screen

`/screeners/get-symbols-by-predefined` takes a Yahoo screen ID in `scrIds` (`day_gainers`, `day_losers`, `most_actives` and others) and a `count`.

```python
def screener(scr_id, count=8):
    body = get("/screeners/get-symbols-by-predefined", scrIds=scr_id, count=count, region="US")
    return body["finance"]["result"][0]["quotes"]
```

## 4. Print the report

Three screens, three requests.

```python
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
```

## 5. Run it

```bash
python yahoo_market_movers.py
```

Real output from a run on OUTPUT_PENDING:

```text
OUTPUT_PENDING
```

The complete script is in [examples/yahoo_market_movers.py](https://github.com/apiwren/api-guides/blob/main/examples/yahoo_market_movers.py).

## Tips

- Other screen IDs include `undervalued_growth_stocks`, `growth_technology_stocks` and `small_cap_gainers`.
- Run it after the US close from cron and post it to Slack or Discord.
- Add `/stock/v3/get-chart` for a sparkline of each mover.

## Next steps

- [Yahoo Finance Turbo on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/yahoo-finance-turbo): all endpoints, plans and the live playground.
- [Yahoo Finance Turbo overview](yahoo-finance-turbo.md) and more tutorials.
- Questions? Email [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com).

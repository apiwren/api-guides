---
title: Yahoo Finance Turbo API for quotes, charts and screeners
description: Yahoo Finance data API with real-time quotes, charts, fundamentals, options, screeners and earnings as JSON. Free plan of 20 requests a month on RapidAPI.
image: /assets/yahoo-finance-turbo.png
---

![Yahoo Finance Turbo](assets/yahoo-finance-turbo.png)

# Yahoo Finance Turbo

**Yahoo Finance data as JSON: quotes, charts, fundamentals, options, holders, filings, screeners and earnings.**

The endpoints use the same paths and response shapes as existing YH Finance clients, so code written for those works after you change the host. Up to 20 symbols per quote call.

[**Subscribe to the free plan on RapidAPI**](https://rapidapi.com/apiwren-apiwren-default/api/yahoo-finance-turbo) · Support: [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com)

## What you get

| Group | Endpoints |
|---|---|
| Quotes and market | `/market/v2/get-quotes`, `/market/v2/get-summary`, `/market/v2/get-movers`, `/market/get-trending-tickers`, `/market/get-spark`, `/auto-complete` |
| Charts | `/stock/v3/get-chart`, `/stock/v2/get-chart` |
| Fundamentals | `/stock/v3/get-profile`, `/stock/v4/get-statistics`, `/stock/get-fundamentals`, `/stock/v2/get-timeseries`, `/stock/get-earnings` |
| Ownership and filings | `/stock/v3/get-holders`, `/stock/get-sec-filings`, `/stock/get-top-holdings`, `/stock/get-fees-and-expenses` |
| Options and futures | `/stock/v3/get-options`, `/stock/get-futures-chain` |
| Analysts | `/stock/get-recommendation-trend`, `/stock/v3/get-upgrades-downgrades`, `/stock/get-what-analysts-are-saying` |
| Screeners and calendars | `/screeners/get-symbols-by-predefined`, `/screeners/list-by-ticker`, `/market/get-earnings` |

## Use cases

- Portfolio trackers and dashboards
- Dividend and value screeners
- Trading bots and alerts
- Spreadsheet and notebook research

## Quick start

1. Subscribe to the free **Basic** plan on [RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/yahoo-finance-turbo) (20 requests a month).
2. Copy your `X-RapidAPI-Key`.
3. Make your first request:

```bash
curl --request GET \
  --url 'https://yahoo-finance-turbo.p.rapidapi.com/market/v2/get-quotes?symbols=AAPL,MSFT&region=US' \
  --header 'X-RapidAPI-Key: YOUR_RAPIDAPI_KEY' \
  --header 'X-RapidAPI-Host: yahoo-finance-turbo.p.rapidapi.com'
```

## Tutorials

- [Build a stock portfolio tracker in Python](tutorial-yahoo-portfolio-tracker.md)
- [Build a dividend stock screener in Python](tutorial-yahoo-dividend-screener.md)
- [Build a daily stock market movers report in Python](tutorial-yahoo-market-movers.md)

Not investment advice.

## Support

Questions, bugs or feature requests: [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com).

[Subscribe to the free plan on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/yahoo-finance-turbo)

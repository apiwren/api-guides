---
title: Shopify Stores API for store lookup, leads and app data
description: Search 3.5 million Shopify stores by country, niche, app, theme and revenue band, or look up any store's apps and theme. Free plan on RapidAPI.
image: /assets/shopify-stores-api.png
---

![Shopify Stores API](assets/shopify-stores-api.png)

# Shopify Stores API

**A database of about 3.5 million Shopify stores, about 2 million of them live, as JSON.**

Look up a store by domain, or search stores by country, industry, niche, installed app or theme and narrow by revenue band, theme pricing, status and creation date. Each record has the theme, technologies, installed apps, ad pixels, estimated revenue band, search traffic estimate, store and SEO scores, domain dates and Shopify Plus signals. Store emails, phones and social links are on the Ultra and Mega plans.

[**Subscribe to the free plan on RapidAPI**](https://rapidapi.com/apiwren-apiwren-default/api/shopify-stores-api-search-apps-leads-contacts) · Support: [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com)

## What you get

| Endpoint | Returns |
|---|---|
| `/stores/{domain}` | One store's full record |
| `/stores` | Stores matching your filters, 50 a page, with a cursor |
| `/apps` | App names with the number of live stores using each |
| `/stores/{domain}/contacts` | One store's emails with verification status, phone and social links (Ultra and Mega) |
| `/contacts` | Stores matching your filters with their contacts, 25 a page (Ultra and Mega) |

On the Basic and Pro plans the contact endpoints return a masked sample of up to 3 records, so you can check the format before you upgrade.

## Use cases

- Lead lists for agencies, app developers and B2B sales
- Competitor store teardowns
- App and theme market research
- Prospect enrichment by domain

## Quick start

1. Subscribe to the free **Basic** plan on [RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/shopify-stores-api-search-apps-leads-contacts) (50 requests a month).
2. Copy your `X-RapidAPI-Key`.
3. Make your first request:

```bash
curl --request GET \
  --url 'https://shopify-stores-api-search-apps-leads-contacts.p.rapidapi.com/stores/arka.com' \
  --header 'X-RapidAPI-Key: YOUR_RAPIDAPI_KEY' \
  --header 'X-RapidAPI-Host: shopify-stores-api-search-apps-leads-contacts.p.rapidapi.com'
```

## Tutorials

- [Tear down a competitor Shopify store in Python](tutorial-shopify-store-teardown.md)
- [Build a Shopify store leads list in Python](tutorial-shopify-store-leads.md)
- [Find which Shopify apps a niche uses with Python](tutorial-shopify-app-usage.md)

## Support

Questions, bugs or feature requests: [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com).

[Subscribe to the free plan on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/shopify-stores-api-search-apps-leads-contacts)

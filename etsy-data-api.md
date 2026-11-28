---
title: Etsy Data API for Python and JavaScript developers
description: Etsy search, listing details, shops and reviews as JSON with one GET request. No Etsy developer account or OAuth. Free plan on RapidAPI.
image: /assets/etsy-data-api.png
---

![Etsy Data API](assets/etsy-data-api.png)

# Etsy Data API

**Etsy search results, listings, shops and reviews as JSON, with only a RapidAPI key.**

Send a keyword, a listing ID or URL, a shop name or a category path. The API reads the live etsy.com page and returns typed fields: price and sale price, variations, images, shipping, rating, review count, favorites, shop sales and admirers. You do not need an Etsy developer account, app approval or OAuth token.

[**Subscribe to the free plan on RapidAPI**](https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews) · Support: [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com)

## What you get

| Endpoint | Returns |
|---|---|
| `/search` | A full Etsy results page (about 55 listings) with price, discount, rating, Bestseller and Star Seller flags, Etsy badges and ad markers |
| `/listing-details` | One listing: price range, sale price, stock, variations, images, materials, favorites, rating, shop and shipping |
| `/listing-reviews` | A listing's rating, review count and newest reviews |
| `/shop-details` | A shop's sales, admirers, rating, reviews, location, sections, owner and team |
| `/shop-listings` | A shop's active listings, 36 a page |
| `/shop-reviews` | Every review of a shop, newest first, with the listing each one is for |
| `/category-listings` | Listings in an Etsy category with its subcategories |
| `/shop-search` | Shops whose name matches a keyword |

Every response has the same `{ data, meta }` shape. Prices are in USD from etsy.com. Not affiliated with Etsy, Inc.

## Use cases

- Product and niche research for Etsy sellers
- Competitor shop tracking: sales, admirers, prices and discounts
- Price and stock monitoring on listings you resell or compete with
- Review analysis for product development
- Tools for AI agents that need Etsy data

## Quick start

1. Subscribe to the free **Basic** plan on [RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews) (50 requests a month; a `/search` call counts as 2).
2. Copy your `X-RapidAPI-Key`.
3. Make your first request:

```bash
curl --request GET \
  --url 'https://etsy-data-api-search-listings-shops-reviews.p.rapidapi.com/listing-details?listing_id=1055314467' \
  --header 'X-RapidAPI-Key: YOUR_RAPIDAPI_KEY' \
  --header 'X-RapidAPI-Host: etsy-data-api-search-listings-shops-reviews.p.rapidapi.com'
```

## Tutorials

- [Build an Etsy price and favorites tracker in Python](tutorial-etsy-price-tracker.md)
- [Compare Etsy competitor shops in Python](tutorial-etsy-shop-competitor-analysis.md)
- [Find trending Etsy niches with Python](tutorial-etsy-niche-finder.md)
- [Summarize Etsy shop reviews and sentiment in Python](tutorial-etsy-review-sentiment.md)

## Support

Questions, bugs or feature requests: [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com).

[Subscribe to the free plan on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews)

---
title: Amazon Data API for product, price and best seller data
description: Amazon search, product details, offers, reviews and best sellers for 23 marketplaces as JSON. A PA-API alternative with a free plan on RapidAPI.
image: /assets/amazon-data-api.png
---

![Amazon Data API](assets/amazon-data-api.png)

# Amazon Data API

**Amazon product data from 23 marketplaces as JSON, read from the live pages.**

Search products, read a product by ASIN, list every seller's offer, pull best-seller rankings, deals, categories, seller feedback and influencer storefronts. Each call reads Amazon's page at that moment or returns a copy at most 10 minutes old (1 hour for best sellers). You need only a RapidAPI key: no PA-API access and no Associates sales requirement.

[**Subscribe to the free plan on RapidAPI**](https://rapidapi.com/apiwren-apiwren-default/api/amazon-data-api-search-product-reviews-best-sellers) · Support: [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com)

## What you get

| Endpoint | Returns |
|---|---|
| `/search` | Keyword search with page, sort, price range and category |
| `/product-details` | One product by ASIN: title, price, images, rating, availability, details table, best sellers rank |
| `/product-reviews` | Rating, star breakdown, the "Customers say" summary and topic tags |
| `/product-offers` | Every seller's offer: price, condition, seller rating, FBA, Prime, delivery |
| `/best-sellers` | Best Sellers, New Releases, Movers and Shakers, Most Wished For, Gift Ideas |
| `/product-lookup` | The product for a UPC, EAN, ISBN or GTIN |
| `/deals` | Today's deals with deal price, savings and percent claimed |
| `/seller-profile`, `/seller-products`, `/seller-reviews` | Third-party seller details, storefront and feedback |
| `/categories`, `/products-by-category`, `/search-autocomplete` | Category tree, category browsing and search suggestions |

Marketplaces: US, CA, MX, BR, GB, DE, FR, ES, IT, NL, BE, SE, PL, TR, AE, SA, EG, IN, JP, SG, AU, IE, ZA. Pass `country` (the UK is `GB`).

## Use cases

- Price-drop alerts and repricing tools
- Product research from best-seller lists
- Buy Box and seller monitoring for brands
- Affiliate sites and comparison shopping
- Barcode lookup for inventory and resellers

## Quick start

1. Subscribe to the free **Basic** plan on [RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/amazon-data-api-search-product-reviews-best-sellers) (100 requests a month).
2. Copy your `X-RapidAPI-Key`.
3. Make your first request:

```bash
curl --request GET \
  --url 'https://amazon-data-api-search-product-reviews-best-sellers.p.rapidapi.com/product-details?asin=B088NRLMPV&country=US' \
  --header 'X-RapidAPI-Key: YOUR_RAPIDAPI_KEY' \
  --header 'X-RapidAPI-Host: amazon-data-api-search-product-reviews-best-sellers.p.rapidapi.com'
```

A JavaScript client and an MCP server for Claude are on npm: see [apiwren/amazon-data-api](https://github.com/apiwren/amazon-data-api).

## Tutorials

- [Build an Amazon price-drop alert in Python](tutorial-amazon-price-drop-alert.md)
- [Find product opportunities in Amazon Best Sellers with Python](tutorial-amazon-best-sellers-report.md)
- [Monitor Amazon sellers and the Buy Box in Python](tutorial-amazon-offers-monitor.md)

## Support

Questions, bugs or feature requests: [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com).

[Subscribe to the free plan on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/amazon-data-api-search-product-reviews-best-sellers)

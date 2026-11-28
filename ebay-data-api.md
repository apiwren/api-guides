---
title: eBay Data API for search, item and seller data
description: eBay search, item details, UPC and ISBN lookup and seller data on 14 eBay sites as JSON. No eBay developer account. Free plan on RapidAPI.
image: /assets/ebay-data-api.png
---

![eBay Data API](assets/ebay-data-api.png)

# eBay Data API

**eBay listings from 14 eBay sites as JSON, with only a RapidAPI key.**

Search listings with filters, read one listing by item ID, find listings for a barcode, and read a seller's feedback profile and active listings. eBay retired the Finding and Shopping APIs on February 5, 2025; this API covers the same public listing data without an eBay developer account or OAuth token.

[**Subscribe to the free plan on RapidAPI**](https://rapidapi.com/apiwren-apiwren-default/api/ebay-data-api-search-item-details-seller) · Support: [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com)

## What you get

| Endpoint | Returns |
|---|---|
| `/search` | Keyword search with sort, condition, price range, buying format, category, free shipping and location filters; 60, 120 or 240 results a page |
| `/item-details` | One listing: price, shipping, condition, quantity sold, images, item specifics, variations, returns, watchers and seller ratings |
| `/product-lookup` | Listings for a UPC, EAN or ISBN |
| `/seller-profile` | A seller's feedback score, percent positive, member since and detailed ratings |
| `/seller-items` | A seller's active listings with the same fields as search |

Sites: US, GB, DE, FR, IT, ES, CA, AU, AT, BE, CH, PL, HK, MY. Pass `country`.

## Use cases

- Price research for resellers and pricing tools
- Competitor seller analysis
- Book and media arbitrage by ISBN or UPC
- Listing monitoring and alerts
- Marketplace dashboards

## Quick start

1. Subscribe to the free **Basic** plan on [RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/ebay-data-api-search-item-details-seller) (50 requests a month).
2. Copy your `X-RapidAPI-Key`.
3. Make your first request:

```bash
curl --request GET \
  --url 'https://ebay-data-api-search-item-details-seller.p.rapidapi.com/search?query=usb%20c%20cable&country=US' \
  --header 'X-RapidAPI-Key: YOUR_RAPIDAPI_KEY' \
  --header 'X-RapidAPI-Host: ebay-data-api-search-item-details-seller.p.rapidapi.com'
```

## Tutorials

- [Research eBay prices for new and used items in Python](tutorial-ebay-price-research.md)
- [Analyze an eBay competitor seller in Python](tutorial-ebay-seller-analysis.md)
- [Look up eBay prices by ISBN, UPC or EAN in Python](tutorial-ebay-barcode-lookup.md)

## Support

Questions, bugs or feature requests: [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com).

[Subscribe to the free plan on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/ebay-data-api-search-item-details-seller)

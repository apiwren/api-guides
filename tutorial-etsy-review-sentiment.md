---
title: Summarize Etsy shop reviews and sentiment in Python
description: Read an Etsy shop's recent reviews and summarize star ratings, sentiment, common themes and complaints with Python and the Etsy Data API.
image: /assets/etsy-data-api.png
---

# Summarize Etsy shop reviews and sentiment in Python

In this tutorial you will build a script that reads a shop's most recent reviews and prints a summary. It shows the star mix, a simple positive, neutral and negative count, and the themes buyers mention (shipping, packaging, quality, gifts, service). It also shows how often the seller replied and which negative reviews to read first. It uses the [Etsy Data API](https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews) and about 65 lines of Python, with no machine learning library.

**What you need:** Python 3.8+, `pip install requests`, and a free RapidAPI key.

## 1. Subscribe to the free plan

1. Open the [Etsy Data API on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews) and subscribe to the free **Basic** plan (50 requests a month; a `/search` call counts as 2).
2. Copy your `X-RapidAPI-Key` and export it:

```bash
export RAPIDAPI_KEY=your_key
```

## 2. A small helper to call the API

The helper sends your key, retries rate limits (HTTP 429) and server errors (5xx) with a growing wait, and stops with the API's error message on anything else.

```python
"""Summarize an Etsy shop's reviews: rating mix, sentiment and common themes.

Uses the Etsy Data API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews
"""
import os, re, sys, time
from collections import Counter
import requests

HOST = "etsy-data-api-search-listings-shops-reviews.p.rapidapi.com"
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

## 3. Fetch the reviews

`/shop-reviews` returns a shop's reviews newest first, with `rating`, `text`, `date`, `seller_response` and the listing reviewed. We read two pages.

```python
def reviews(shop, pages=2):
    out = []
    for page in range(1, pages + 1):
        data = get("/shop-reviews", shop=shop, page=page)["data"]
        out += data["reviews"]
        if not data["has_next_page"]:
            break
    return out
```

## 4. Label sentiment and themes

A word list is enough for a first pass: a review is negative when it has 1 or 2 stars or more negative words than positive ones. Themes are word groups. Edit the lists for your product category.

```python
POSITIVE = {"love", "beautiful", "perfect", "great", "gorgeous", "amazing", "quality",
            "fast", "cute", "recommend", "happy", "lovely", "excellent", "stunning"}
NEGATIVE = {"broken", "late", "damaged", "wrong", "disappointed", "small", "never",
            "missing", "poor", "cheap", "refund", "slow", "cracked", "smell"}
THEMES = {"shipping": {"shipping", "arrived", "delivery", "fast", "quickly", "late"},
          "packaging": {"packaged", "packaging", "wrapped", "box"},
          "quality": {"quality", "made", "sturdy", "cracked", "broken", "damaged"},
          "gift": {"gift", "birthday", "christmas", "present"},
          "service": {"seller", "responsive", "communication", "responds", "helpful"}}


def words(text):
    return set(re.findall(r"[a-z']+", (text or "").lower()))


def label(review):
    w = words(review["text"])
    pos, neg = len(w & POSITIVE), len(w & NEGATIVE)
    # negative: a 1 or 2 star rating, or more negative words than positive ones
    if review["rating"] in (1, 2) or neg - pos == max(neg - pos, 1):
        return "negative"
    return "positive" if pos or review["rating"] == 5 else "neutral"
```

## 5. Print the summary



```python
def main(shop):
    rs = reviews(shop)
    stars = Counter(r["rating"] for r in rs)
    moods = Counter(label(r) for r in rs)
    themes = Counter(t for r in rs for t, keys in THEMES.items() if words(r["text"]) & keys)
    print(f"{shop}: {len(rs)} recent reviews")
    print("stars:     " + "  ".join(f"{s}*: {stars.get(s, 0)}" for s in (5, 4, 3, 2, 1)))
    print("sentiment: " + "  ".join(f"{m}: {moods.get(m, 0)}" for m in ("positive", "neutral", "negative")))
    print("themes:    " + ", ".join(f"{t} ({n})" for t, n in themes.most_common()))
    print(f"seller replied to {sum(1 for r in rs if r['seller_response'])} reviews")
    for r in [r for r in rs if label(r) == "negative"][:3]:
        print(f"  {r['rating']}* {r['date']}: {r['text'][:110]}")


if __name__ == "__main__":
    main(sys.argv[1] if sys.argv[1:] else "AbbyLimworkshop")
```

## 6. Run it

```bash
python etsy_review_sentiment.py AbbyLimworkshop
```

Real output from a run on 2026-11-28:

```text
AbbyLimworkshop: 28 recent reviews
stars:     5*: 26  4*: 1  3*: 0  2*: 1  1*: 0
sentiment: positive: 27  neutral: 0  negative: 1
themes:    gift (6), quality (5), shipping (4), service (4), packaging (3)
seller replied to 0 reviews
  2* 2026-11-09: Is it beautiful? Yes! Is it practical? Absolutely not. I appreciate the work it took, and its pretty to look a
```

The complete script is in [examples/etsy_review_sentiment.py](https://github.com/apiwren/api-guides/blob/main/examples/etsy_review_sentiment.py). It is also a [GitHub Gist](https://gist.github.com/terrelllouis056-gi/ab9c18dd634cda64f20b78611f49c5e6) you can fork or embed.

## Tips

- For better sentiment, send the review texts to an LLM or a library such as VADER; the data fetching stays the same.
- Run it on competitors to find what their buyers complain about, then fix it in your own listings.
- Each review has `listing.id`, so you can group feedback by product.

## Next steps

- [Etsy Data API on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/etsy-data-api-search-listings-shops-reviews): all endpoints, plans and the live playground.
- [Etsy Data API overview](etsy-data-api.md) and more tutorials.
- Questions? Email [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com).

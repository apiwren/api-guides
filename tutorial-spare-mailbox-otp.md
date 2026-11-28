---
title: Extract an OTP code from a temp email in Python
description: Create a disposable inbox, wait for a verification email and read the OTP code or magic link already extracted, with Python and the Spare Mailbox API.
image: /assets/spare-mailbox-temp-email-api.png
---

# Extract an OTP code from a temp email in Python

In this tutorial you will build a script that creates a disposable email address, waits for a verification email to arrive, and prints the one-time code and magic link. The API extracts both for you, so there is no HTML parsing. It uses the [Spare Mailbox Temp Email API](https://rapidapi.com/apiwren-apiwren-default/api/spare-mailbox-temp-email-api) and about 45 lines of Python.

**What you need:** Python 3.8+, `pip install requests`, and a free RapidAPI key.

## 1. Subscribe to the free plan

1. Open the [Spare Mailbox Temp Email API on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/spare-mailbox-temp-email-api) and subscribe to the free **Basic** plan (50 requests a month).
2. Copy your `X-RapidAPI-Key` and export it:

```bash
export RAPIDAPI_KEY=your_key
```

## 2. A small helper to call the API

The helper sends your key, retries rate limits (HTTP 429) and server errors (5xx) with a growing wait, and stops with the API's error message on anything else.

```python
"""Create a disposable inbox and wait for a verification code or magic link.

Uses the Spare Mailbox Temp Email API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/spare-mailbox-temp-email-api
"""
import os, sys, time
import requests

HOST = "spare-mailbox-temp-email-api.p.rapidapi.com"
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

## 3. Create an address and wait for the code

`/emails/generate` returns a new address. `/emails/inbox` lists its messages newest first, and each entry already has `otp` and `magicLink` fields. We poll every 5 seconds for up to 5 minutes.

```python
def new_address():
    return get("/emails/generate")["email"]


def wait_for_code(address, timeout=300, every=5):
    """Poll the inbox until a message with an OTP or magic link arrives."""
    for _ in range(timeout // every):
        for msg in get("/emails/inbox", email=address):
            if msg["otp"] or msg["magicLink"]:
                return msg
        time.sleep(every)
    raise TimeoutError(f"no code for {address} after {timeout}s")
```

## 4. Read the full message

`/emails/message` takes the message `id` and returns `textBody`, `htmlBody` and `attachments` when you need more than the code.

```python
if __name__ == "__main__":
    address = sys.argv[1] if sys.argv[1:] else new_address()
    print(f"inbox: {address}")
    print("send the verification email to it now (sign up with it in your app)...")
    msg = wait_for_code(address)
    print(f"from:    {msg['fromAddr']}")
    print(f"subject: {msg['subject']}")
    print(f"otp:     {msg['otp']}")
    print(f"link:    {msg['magicLink']}")
    full = get("/emails/message", id=msg["id"])
    print(f"body:    {full['textBody'][:120]!r}")
```

## 5. Run it

```bash
python spare_mailbox_otp.py
```

Real output from a run on OUTPUT_PENDING:

```text
OUTPUT_PENDING
```

The complete script is in [examples/spare_mailbox_otp.py](https://github.com/apiwren/api-guides/blob/main/examples/spare_mailbox_otp.py).

## Tips

- Pass an existing address as the first argument to read its inbox again.
- Each poll is one request; on the free plan poll every 10 to 15 seconds.
- Use a new address per test run so old messages never match.

## Next steps

- [Spare Mailbox Temp Email API on RapidAPI](https://rapidapi.com/apiwren-apiwren-default/api/spare-mailbox-temp-email-api): all endpoints, plans and the live playground.
- [Spare Mailbox Temp Email API overview](spare-mailbox-temp-email-api.md) and more tutorials.
- Questions? Email [terrelllouis056@gmail.com](mailto:terrelllouis056@gmail.com).

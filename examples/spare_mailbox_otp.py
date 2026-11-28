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


def new_address():
    return get("/emails/generate")["email"]


def wait_for_codes(address, timeout=120, every=15):
    """Poll the inbox until messages with an OTP or magic link arrive."""
    for _ in range(timeout // every):
        found = [m for m in get("/emails/inbox", email=address) if m["otp"] or m["magicLink"]]
        if found:
            return found
        time.sleep(every)
    raise TimeoutError(f"no code for {address} after {timeout}s")


if __name__ == "__main__":
    address = sys.argv[1] if sys.argv[1:] else new_address()
    print(f"inbox: {address}")
    print("send the verification email to it now (sign up with it in your app)...")
    messages = wait_for_codes(address)
    for msg in messages:
        print(f"\nsubject: {msg['subject']}")
        print(f"otp:     {msg['otp']}")
        print(f"link:    {msg['magicLink']}")
    full = get("/emails/message", id=messages[-1]["id"])
    print(f"\nfull text of the oldest one: {full['textBody'][:120]!r}")

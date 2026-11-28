"""pytest end-to-end test of a signup email with a disposable inbox.

Uses the Spare Mailbox Temp Email API on RapidAPI:
https://rapidapi.com/apiwren-apiwren-default/api/spare-mailbox-temp-email-api

Run:  SIGNUP_URL=https://your-app.example/api/signup pytest -s test_signup_email.py
"""
import os, re, sys, time
import pytest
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


@pytest.fixture
def inbox():
    """A fresh address for each test, so tests never read each other's mail."""
    return os.environ.get("INBOX_ADDRESS") or get("/emails/generate")["email"]


def wait_for_message(address, subject_pattern, timeout=120, every=3):
    for _ in range(timeout // every):
        for msg in get("/emails/inbox", email=address):
            if re.search(subject_pattern, msg["subject"] or "", re.I):
                return msg
        time.sleep(every)
    pytest.fail(f"no message matching {subject_pattern!r} for {address} in {timeout}s")


def sign_up(address):
    """Replace with your app's signup: an HTTP call, or a Playwright form fill."""
    url = os.environ.get("SIGNUP_URL")
    if url:
        requests.post(url, json={"email": address, "password": "Test-password-1"}, timeout=30).raise_for_status()
    else:
        print(f"\nno SIGNUP_URL set: send a verification email to {address} by hand")


def test_signup_sends_verification_code(inbox):
    sign_up(inbox)
    msg = wait_for_message(inbox, r"verif|confirm|code")
    print(f"\n{inbox} got {msg['subject']!r} from {msg['fromAddr']}, otp={msg['otp']}")
    assert msg["otp"] or msg["magicLink"], "email has no code or link"
    if msg["otp"]:
        assert re.fullmatch(r"\d{4,8}", msg["otp"])

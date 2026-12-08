import hashlib
import hmac
import json

from main import verify_webhook

SECRET = "whsec_test"
BODY = json.dumps({"event": "test", "timestamp": "2026-01-01T00:01:00Z", "data": {}}).encode()
NOW = 1767225600.0  # 2026-01-01T00:00:00Z
sign = lambda b: hmac.new(SECRET.encode(), b, hashlib.sha256).hexdigest()


def test_valid():
    assert verify_webhook(BODY, sign(BODY), SECRET, now=NOW)


def test_tampered_or_missing():
    assert not verify_webhook(BODY + b" ", sign(BODY), SECRET, now=NOW)
    assert not verify_webhook(BODY, None, SECRET, now=NOW)


def test_stale():
    assert not verify_webhook(BODY, sign(BODY), SECRET, now=NOW + 600)
    assert verify_webhook(BODY, sign(BODY), SECRET, now=NOW + 600, tolerance=0)

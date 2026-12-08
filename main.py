import hashlib
import hmac
import json
import os
import time
from datetime import datetime

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request

load_dotenv()
SECRET = os.environ.get("CONCIERGE_WEBHOOK_SECRET", "")
if not SECRET:
    print("CONCIERGE_WEBHOOK_SECRET is not set: signatures will NOT be checked.")


def verify_webhook(raw: bytes, signature: str | None, secret: str, tolerance: float = 300, now: float | None = None) -> bool:
    """Checks X-Concierge-Signature (hex HMAC-SHA256 of the raw body). The signature has no
    timestamp, so bodies whose `timestamp` is more than `tolerance` seconds off are rejected too."""
    if not signature:
        return False
    expected = hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature):
        return False
    if tolerance:
        try:
            ts = datetime.fromisoformat(json.loads(raw)["timestamp"].replace("Z", "+00:00")).timestamp()
        except (KeyError, ValueError, TypeError):
            return False
        if abs((now or time.time()) - ts) > tolerance:
            return False
    return True


app = FastAPI(title="Concierge webhooks quickstart")


@app.post("/webhooks/concierge", status_code=204)
async def concierge_webhook(request: Request):
    raw = await request.body()  # raw bytes: the signature covers exactly these
    if SECRET and not verify_webhook(raw, request.headers.get("x-concierge-signature"), SECRET):
        raise HTTPException(401, "invalid signature")
    payload = json.loads(raw)
    print(f"[{payload.get('timestamp')}] {payload.get('event')} {json.dumps(payload.get('data'))}")
    # Route on payload["event"]: ticket_created, ticket_closed, ticket_assigned, ticket_escalated,
    # ticket_message, csat_received, agent_status_changed, test.

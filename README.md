# Concierge webhooks quickstart (FastAPI)

A FastAPI app that receives [Concierge](https://conciergetickets.net) webhooks, verifies the signature and logs every event.

## Run (Python 3.10+)

```sh
cp .env.example .env            # set CONCIERGE_WEBHOOK_SECRET
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Expose port 8000 (e.g. `cloudflared tunnel --url http://localhost:8000`), add `https://<tunnel>/webhooks/concierge` in Dashboard → Settings → Webhooks with a secret, and press **Test**.

## Verification

`X-Concierge-Signature` is the hex HMAC-SHA256 of the **raw** request body with your secret. `verify_webhook` in [`main.py`](main.py) compares it in constant time and, since the signature has no timestamp, rejects bodies whose `timestamp` is more than 5 minutes off.

Payload: `{"event": "...", "timestamp": "ISO-8601", "data": {...}}`. Events: `ticket_created`, `ticket_closed`, `ticket_assigned`, `ticket_escalated`, `ticket_message`, `csat_received`, `agent_status_changed`, `test`.

## Tests

```sh
pip install pytest && pytest
```

## Using the SDK instead

The official Python SDK (`pip install conciergetickets`) ships the same verification helper plus REST and Tools clients; swap it in once it's published.

## License

MIT

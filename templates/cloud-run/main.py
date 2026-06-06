import base64
import json
import logging
from fastapi import FastAPI, Request, HTTPException

app = FastAPI()
log = logging.getLogger("uvicorn")


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/ingest")
async def ingest(req: Request) -> dict:
    """Direct HTTP ingestion endpoint."""
    body = await req.json()
    log.info(json.dumps({"event": "ingest", "id": body.get("id")}))
    return {"accepted": True}


@app.post("/pubsub")
async def pubsub_push(req: Request) -> dict:
    """Pub/Sub push subscriber. Pub/Sub wraps the payload in envelope.message.data (base64)."""
    envelope = await req.json()
    msg = envelope.get("message")
    if not msg or "data" not in msg:
        raise HTTPException(400, "missing message.data")
    payload = json.loads(base64.b64decode(msg["data"]))
    log.info(json.dumps({"event": "pubsub", "id": payload.get("id")}))
    return {}

import base64
import json
from fastapi import FastAPI, Request, HTTPException

app = FastAPI()


@app.post("/pubsub")
async def consume(req: Request) -> dict:
    envelope = await req.json()
    msg = envelope.get("message")
    if not msg:
        raise HTTPException(400, "missing message")
    payload = json.loads(base64.b64decode(msg["data"]))
    # business logic here
    return {}

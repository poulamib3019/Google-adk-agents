---
name: cloud-run-function
description: Author a Cloud Run service or Gen2 Cloud Function. Use when the plan calls for an HTTP, Pub/Sub-triggered, or scheduled compute. Produces handler + Dockerfile + service.yaml from templates/cloud-run/.
---

# cloud-run-function

## Layout

```
src/<service>/
  main.py
  requirements.txt
  Dockerfile
  service.yaml
  README.md
tests/<service>/test_main.py
```

Copy from `templates/cloud-run/`.

## Handler (FastAPI flavor)

```python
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
    body = await req.json()
    # ... business logic ...
    log.info(json.dumps({"event": "ingest", "id": body.get("id")}))
    return {"accepted": True}
```

For Pub/Sub push, the body is `{"message": {"data": "<base64>", "attributes": {...}}}` — decode `data` and process.

## Dockerfile (distroless)

```dockerfile
FROM python:3.12-slim AS build
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM gcr.io/distroless/python3-debian12
WORKDIR /app
COPY --from=build /install /usr/local
COPY . .
ENV PORT=8080
CMD ["-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

## service.yaml (knative)

```yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: <service>
  annotations:
    run.googleapis.com/ingress: internal-and-cloud-load-balancing
spec:
  template:
    metadata:
      annotations:
        run.googleapis.com/execution-environment: gen2
        run.googleapis.com/startup-cpu-boost: "true"
        autoscaling.knative.dev/maxScale: "10"
        autoscaling.knative.dev/minScale: "0"
    spec:
      serviceAccountName: <wif-sa>@<project>.iam.gserviceaccount.com
      containerConcurrency: 80
      timeoutSeconds: 300
      containers:
        - image: REGION-docker.pkg.dev/PROJECT/REPO/<service>:TAG
          resources:
            limits: { cpu: "1", memory: "512Mi" }
          env:
            - name: ENV
              value: dev
```

## Hard rules

- Health endpoint at `GET /healthz` — required by the deploy workflow.
- Structured JSON logging — Cloud Logging parses `severity`, `trace`, `message`.
- No JSON service-account keys mounted as secrets — Workload Identity only.
- Cite: https://cloud.google.com/run/docs/configuring/services/cpu and https://cloud.google.com/run/docs/configuring/services/containers

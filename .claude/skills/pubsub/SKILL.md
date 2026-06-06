---
name: pubsub
description: Author Pub/Sub topics, subscriptions, dead-letter, and schemas. Use when async messaging is in the plan. Enforces DLT on every subscription.
---

# pubsub

## Topic + sub + DLT (copy from `templates/pubsub/topic.tf`)

```hcl
resource "google_pubsub_topic" "events" {
  name = "${var.env}-${var.domain}-events"
  message_retention_duration = "604800s"  # 7 days
  schema_settings {
    schema   = google_pubsub_schema.events.id
    encoding = "JSON"
  }
}

resource "google_pubsub_topic" "events_dlq" {
  name = "${google_pubsub_topic.events.name}-dlq"
  message_retention_duration = "604800s"
}

resource "google_pubsub_subscription" "events_sub" {
  name  = "${google_pubsub_topic.events.name}-sub"
  topic = google_pubsub_topic.events.id

  ack_deadline_seconds       = 30
  message_retention_duration = "604800s"

  push_config {
    push_endpoint = var.push_endpoint   # Cloud Run URL
    oidc_token {
      service_account_email = var.invoker_sa
      audience              = var.push_endpoint
    }
    attributes = { x-goog-version = "v1" }
  }

  retry_policy {
    minimum_backoff = "10s"
    maximum_backoff = "600s"
  }

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.events_dlq.id
    max_delivery_attempts = 5
  }
}
```

## Subscriber (Python, push handler)

```python
import base64, json
from fastapi import FastAPI, Request, HTTPException

app = FastAPI()

@app.post("/pubsub")
async def consume(req: Request):
    envelope = await req.json()
    if "message" not in envelope:
        raise HTTPException(400, "no message")
    payload = json.loads(base64.b64decode(envelope["message"]["data"]))
    # ... business ...
    return {}  # 200 acks
```

## Hard rules

- **Every** sub has a `dead_letter_policy`.
- Push subs targeting Cloud Run **always** have `oidc_token`.
- Schemas declared on the topic — encoding `JSON` for human-readable, `BINARY` (Avro) for high-throughput.
- Schema evolution: `BACKWARD` compatibility unless plan approves otherwise.
- Cite: https://cloud.google.com/pubsub/docs/handling-failures

# Pub/Sub template

Topic + DLT + push subscription with OIDC auth toward a Cloud Run endpoint. Adjust ack_deadline and retry as needed.

Copy `topic.tf` to `infra/pubsub/<domain>/topic.tf` and `subscriber.py` into the consuming Cloud Run service.

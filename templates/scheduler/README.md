# Cloud Scheduler template

Pub/Sub-target job. UTC, 320s deadline, 3 retries with exponential backoff.

Copy to `infra/scheduler/<name>/job.tf`. Wire `target_topic` to the topic created by the `pubsub` template.

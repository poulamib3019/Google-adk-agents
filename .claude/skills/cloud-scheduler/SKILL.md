---
name: cloud-scheduler
description: Author Cloud Scheduler jobs (Terraform). Use when the plan needs a cron trigger. Prefers Pub/Sub target over HTTP for decoupling.
---

# cloud-scheduler

## Skeleton (copy from `templates/scheduler/job.tf`)

```hcl
resource "google_cloud_scheduler_job" "<name>" {
  project          = var.project_id
  region           = var.region
  name             = "<env>-<domain>-<name>"
  description      = "Triggers ${var.target_topic} at ${var.schedule}"
  schedule         = var.schedule       # "0 6 * * *"
  time_zone        = "UTC"
  attempt_deadline = "320s"

  pubsub_target {
    topic_name = "projects/${var.project_id}/topics/${var.target_topic}"
    data       = base64encode(jsonencode({
      run_date = "$${time.format(time.now(), 'yyyy-MM-dd')}"
    }))
  }

  retry_config {
    retry_count          = 3
    max_backoff_duration = "3600s"
    min_backoff_duration = "5s"
  }
}
```

## When you must use HTTP target

If targeting a Cloud Run endpoint without a Pub/Sub intermediate:

```hcl
http_target {
  uri         = "https://<svc>-<hash>.a.run.app/<path>"
  http_method = "POST"
  oidc_token {
    service_account_email = google_service_account.scheduler_invoker.email
    audience              = "https://<svc>-<hash>.a.run.app/"
  }
}
```

Cite: https://cloud.google.com/scheduler/docs/http-target-auth

## Hard rules

- Cron `time_zone` is `UTC` unless the plan explicitly says otherwise.
- Set `attempt_deadline` — default of 180s is often too short.
- Validate cron with `croniter` in the unit test.
- One job, one target. No branching inside the target.

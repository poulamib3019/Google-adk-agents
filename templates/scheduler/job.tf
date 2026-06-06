variable "project_id"   { type = string }
variable "region"       { type = string  default = "us-central1" }
variable "name"         { type = string }
variable "schedule"     { type = string }                # e.g. "0 6 * * *"
variable "target_topic" { type = string }                # Pub/Sub topic name
variable "payload"      { type = map(string) default = {} }

resource "google_cloud_scheduler_job" "this" {
  project          = var.project_id
  region           = var.region
  name             = var.name
  description      = "Publishes to ${var.target_topic} at ${var.schedule}"
  schedule         = var.schedule
  time_zone        = "UTC"
  attempt_deadline = "320s"

  pubsub_target {
    topic_name = "projects/${var.project_id}/topics/${var.target_topic}"
    data       = base64encode(jsonencode(var.payload))
  }

  retry_config {
    retry_count          = 3
    min_backoff_duration = "5s"
    max_backoff_duration = "3600s"
  }
}

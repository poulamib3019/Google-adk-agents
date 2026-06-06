variable "project_id"    { type = string }
variable "env"           { type = string }
variable "domain"        { type = string }
variable "push_endpoint" { type = string }
variable "invoker_sa"    { type = string }

locals {
  topic_name = "${var.env}-${var.domain}-events"
}

resource "google_pubsub_topic" "events" {
  project                    = var.project_id
  name                       = local.topic_name
  message_retention_duration = "604800s"
}

resource "google_pubsub_topic" "events_dlq" {
  project                    = var.project_id
  name                       = "${local.topic_name}-dlq"
  message_retention_duration = "604800s"
}

resource "google_pubsub_subscription" "events_sub" {
  project                    = var.project_id
  name                       = "${local.topic_name}-sub"
  topic                      = google_pubsub_topic.events.id
  ack_deadline_seconds       = 30
  message_retention_duration = "604800s"

  push_config {
    push_endpoint = var.push_endpoint
    oidc_token {
      service_account_email = var.invoker_sa
      audience              = var.push_endpoint
    }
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

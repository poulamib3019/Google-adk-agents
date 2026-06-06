variable "project_id" { type = string }
variable "region"     { type = string  default = "us-central1" }
variable "bucket"     { type = string }
variable "writers"    { type = list(string) default = [] }
variable "readers"    { type = list(string) default = [] }

resource "google_storage_bucket" "this" {
  project                     = var.project_id
  name                        = var.bucket
  location                    = var.region
  storage_class               = "STANDARD"
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = false

  versioning { enabled = true }

  lifecycle_rule {
    condition { age = 30 }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }

  lifecycle_rule {
    condition {
      num_newer_versions      = 3
      days_since_noncurrent_time = 30
    }
    action { type = "Delete" }
  }
}

resource "google_storage_bucket_iam_member" "writers" {
  for_each = toset(var.writers)
  bucket   = google_storage_bucket.this.name
  role     = "roles/storage.objectCreator"
  member   = each.value
}

resource "google_storage_bucket_iam_member" "readers" {
  for_each = toset(var.readers)
  bucket   = google_storage_bucket.this.name
  role     = "roles/storage.objectViewer"
  member   = each.value
}

output "bucket_name" { value = google_storage_bucket.this.name }
output "bucket_url"  { value = google_storage_bucket.this.url }

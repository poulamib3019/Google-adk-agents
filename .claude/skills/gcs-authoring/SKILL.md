---
name: gcs-authoring
description: Author GCS buckets (Terraform) and object I/O (Python google-cloud-storage). Use when the plan calls for Cloud Storage. Enforces uniform bucket-level access, lifecycle rules, and least-privilege IAM.
---

# gcs-authoring

## What to produce

1. **Bucket Terraform**: copy `templates/gcs/terraform/main.tf` to `infra/gcs/<bucket>/`. Fill in the variables block; never inline literals for project ID or region.
2. **Object I/O Python**: copy `templates/gcs/python/storage.py` to `src/<feature>/storage.py`. Adjust only function names and content-type handling.

## Mandatory bucket settings

```hcl
uniform_bucket_level_access = true
public_access_prevention    = "enforced"
versioning { enabled = true }

lifecycle_rule {
  condition { age = 30 }
  action    { type = "SetStorageClass" storage_class = "NEARLINE" }
}
lifecycle_rule {
  condition { num_newer_versions = 3 days_since_noncurrent_time = 30 }
  action    { type = "Delete" }
}
```

## IAM bindings — copy-paste roles

| Use case | Role |
|---|---|
| Writer (workload) | `roles/storage.objectCreator` |
| Reader (workload) | `roles/storage.objectViewer` |
| Writer + delete | `roles/storage.objectUser` |
| Bucket admin (humans only) | `roles/storage.admin` |

Never grant `roles/storage.admin` to a workload SA.

## Object I/O snippets

```python
from google.cloud import storage

def upload_bytes(bucket: str, key: str, data: bytes, content_type: str) -> None:
    client = storage.Client()
    blob = client.bucket(bucket).blob(key)
    blob.upload_from_string(data, content_type=content_type)

def download_bytes(bucket: str, key: str) -> bytes:
    return storage.Client().bucket(bucket).blob(key).download_as_bytes()
```

## Hard rules

- Bucket names: `<project-id>-<purpose>` (e.g. `acme-prod-orders-raw`).
- Never set `bucket_policy_only=false` — Uniform BLA only.
- Cite: https://cloud.google.com/storage/docs/uniform-bucket-level-access

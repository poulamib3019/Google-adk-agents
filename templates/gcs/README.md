# GCS template

- `terraform/main.tf` — bucket with Uniform BLA, PAP enforced, versioning, lifecycle to NEARLINE at 30d, delete noncurrent at 30d.
- `python/storage.py` — minimal object I/O.

Copy into `infra/gcs/<bucket>/` and `src/<feature>/storage.py` respectively, then customize.

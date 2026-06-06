# Cloud Run template (Gen2)

FastAPI handler with `/healthz`, `/ingest` (HTTP), and `/pubsub` (push). Distroless image. Workload Identity ready.

Copy to `src/<service>/`. The deploy workflow builds the image with Buildpacks or Docker, pushes to Artifact Registry, and applies `service.yaml` via `gcloud run services replace`.

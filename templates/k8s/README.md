# Kubernetes (GKE) template

Deployment + Service + ServiceAccount (Workload Identity). Distroless-friendly: non-root, read-only root FS, dropped capabilities, digest-pinned image.

Copy under `infra/k8s/<workload>/base/`. Wrap with Kustomize overlays per env.

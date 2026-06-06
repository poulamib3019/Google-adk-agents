---
name: k8s-deploy
description: Author Kubernetes manifests for GKE Autopilot or Standard. Use when the plan justifies GKE over Cloud Run. Enforces Workload Identity, probes, resource limits, non-root containers.
---

# k8s-deploy

## Layout (Kustomize, not Helm)

```
infra/k8s/<workload>/
  base/
    deployment.yaml
    service.yaml
    serviceaccount.yaml
    kustomization.yaml
  overlays/
    dev/  kustomization.yaml
    staging/
    prod/
```

## Deployment skeleton (copy from `templates/k8s/deployment.yaml`)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <workload>
spec:
  replicas: 2
  selector:
    matchLabels: { app: <workload> }
  template:
    metadata:
      labels: { app: <workload> }
    spec:
      serviceAccountName: <workload>-ksa
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        fsGroup: 1000
      containers:
        - name: app
          image: REGION-docker.pkg.dev/PROJECT/REPO/<workload>@sha256:<digest>
          ports:
            - containerPort: 8080
          resources:
            requests: { cpu: "100m", memory: "128Mi" }
            limits:   { cpu: "500m", memory: "512Mi" }
          readinessProbe:
            httpGet: { path: /healthz, port: 8080 }
            initialDelaySeconds: 5
            periodSeconds: 5
          livenessProbe:
            httpGet: { path: /healthz, port: 8080 }
            initialDelaySeconds: 15
            periodSeconds: 20
          securityContext:
            readOnlyRootFilesystem: true
            allowPrivilegeEscalation: false
            capabilities: { drop: ["ALL"] }
```

## ServiceAccount with Workload Identity

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: <workload>-ksa
  annotations:
    iam.gke.io/gcp-service-account: <workload>-sa@<project>.iam.gserviceaccount.com
```

GCP-side binding:

```bash
gcloud iam service-accounts add-iam-policy-binding \
  <workload>-sa@<project>.iam.gserviceaccount.com \
  --role roles/iam.workloadIdentityUser \
  --member "serviceAccount:<project>.svc.id.goog[<ns>/<workload>-ksa]"
```

## Hard rules

- Images pinned by digest (`@sha256:...`), not tag.
- `kubeconform --strict` and `kustomize build` must pass in CI.
- No `default` service account.
- No `latest` tags.
- Cite: https://cloud.google.com/kubernetes-engine/docs/how-to/workload-identity

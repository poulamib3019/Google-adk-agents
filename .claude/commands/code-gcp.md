---
description: Phase 4 — implement the approved plan. Delegates to the right per-service engineer agent(s).
argument-hint: "<slug>"
---

You are at **Phase 4: CODE** of the workspace workflow.

Preconditions (verify before doing anything):

- [ ] `plans/$ARGUMENTS.md` exists.
- [ ] `plans/$ARGUMENTS.md` has `Status: approved`.
- [ ] `docs/architecture/$ARGUMENTS.excalidraw` exists.

If any are missing, refuse and point the developer back to the right phase.

Then:

1. Read the plan's "GCP resources to create" table.
2. For **each** resource, delegate to the matching per-service engineer agent:
   - GCS → `gcs-engineer`
   - BigQuery → `bigquery-engineer`
   - Cloud Run / Functions → `cloud-run-engineer`
   - Workflows → `workflows-engineer`
   - Cloud Scheduler → `scheduler-engineer`
   - Pub/Sub → `pubsub-engineer`
   - GKE / K8s → `k8s-engineer`
3. Apply **`karpathy-guidelines`** to every edit — surgical changes only.
4. When all engineers are done, tell the developer: **"Code written. Run `/test-gcp $ARGUMENTS` to execute + verify."**

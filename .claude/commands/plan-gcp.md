---
description: Phase 1 — write a numbered plan to plans/<slug>.md for the GCP work the developer just described.
argument-hint: "<short description of the ask>"
---

You are about to start **Phase 1: PLAN** of the workspace workflow.

Delegate to the **`gcp-planner`** agent with the developer's ask: `$ARGUMENTS`.

Before the planner runs, confirm:

1. The slug name (kebab-case, e.g. `orders-ingest-pipeline`). Ask the developer if not obvious.
2. The target environment (dev / staging / prod).
3. The target GCP project ID.

After the planner runs:

- The plan file lives at `plans/<slug>.md` with `Status: draft`.
- Tell the developer: **"Plan is at `plans/<slug>.md`. Review it, then run `/architect-gcp <slug>` to draw the LLD."**
- **Do not proceed to architecture or code yourself.** Stop and wait.

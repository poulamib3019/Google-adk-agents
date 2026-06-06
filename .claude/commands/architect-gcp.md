---
description: Phase 2 — draw the Low-Level Design diagram in Excalidraw for an existing plan.
argument-hint: "<slug>"
---

You are about to start **Phase 2: ARCHITECT** of the workspace workflow.

Prerequisites:

- `plans/$ARGUMENTS.md` must exist. If missing, refuse and tell the developer to run `/plan-gcp` first.

Delegate to the **`gcp-architect`** agent with slug `$ARGUMENTS`. It will:

1. Read the plan.
2. Consult the `excalidraw-lld` skill.
3. Write `docs/architecture/$ARGUMENTS.excalidraw` and `docs/architecture/$ARGUMENTS.md`.

After the architect runs:

- Tell the developer: **"LLD at `docs/architecture/$ARGUMENTS.excalidraw`. Open at excalidraw.com → File → Open. When you're ready to sign off, run `/approve $ARGUMENTS`."**
- **Do not start coding.** Stop and wait for approval.

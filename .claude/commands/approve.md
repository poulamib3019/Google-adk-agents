---
description: Phase 3 — present plan + LLD bundle and request explicit developer approval before any code is written.
argument-hint: "<slug>"
---

You are at **Phase 3: APPROVAL** of the workspace workflow.

Do this:

1. Read `plans/$ARGUMENTS.md` and `docs/architecture/$ARGUMENTS.md`.
2. Render a short bundle to the developer:
   - Plan goal (one line).
   - GCP resources to create (table from the plan).
   - IAM bindings (table from the plan).
   - Cost estimate.
   - Diagram path (so they can open it).
3. Ask the developer **exactly** this question, and **wait for a yes/no**:

   > Do you approve this plan? Reply **APPROVE <slug>** to proceed to `/code-gcp <slug>`, or list changes you want first.

4. If APPROVE:
   - Update `plans/$ARGUMENTS.md`: change `Status: draft` → `Status: approved`.
   - Tell the developer: **"Approved. Run `/code-gcp $ARGUMENTS` when you're ready to implement."**
5. If changes:
   - Hand off back to `gcp-planner` (or `gcp-architect` if the LLD changes) and update the file.
   - Re-run `/approve $ARGUMENTS` after.

**Do not skip the explicit APPROVE. No code is written without it.**

# gcp_project_with_claude_code

This repository is a **Claude Code workspace for GCP data engineers**. It is opinionated: every change goes through a strict workflow before any code is written.

> Read this file in full before doing anything. It is the contract between you (Claude) and the developer.

---

## The Workflow — non-negotiable

For **every** developer request that touches code, infrastructure, or data, follow this sequence:

```
1. PLAN       → produce a written plan in plans/<slug>.md
2. ARCHITECT  → produce an LLD diagram (Excalidraw) in docs/architecture/<slug>.excalidraw
3. APPROVAL   → present plan + diagram, ask the developer to approve (ExitPlanMode)
4. CODE       → implement; one feature per branch; surgical edits only
5. EXECUTE    → run the artifact end-to-end against a sandbox project / emulator
6. UNIT TEST  → unit + integration tests must pass before reporting "done"
```

**You may not skip a step.** If the request is trivial (typo, one-line fix), still announce that you are skipping plan/architect and ask the developer to confirm.

A request like *"create a Pub/Sub topic and wire it to a Cloud Run subscriber"* is **not** trivial. Plan it.

---

## Slash commands that drive the workflow

| Command | Phase | What it does |
|---|---|---|
| `/plan-gcp <ask>` | 1 | Invokes the `gcp-planner` agent; writes a numbered plan to `plans/`. |
| `/architect-gcp <slug>` | 2 | Invokes `gcp-architect`; produces an Excalidraw LLD next to the plan. |
| `/approve <slug>` | 3 | Bundles plan + diagram and exits plan mode for sign-off. |
| `/code-gcp <slug>` | 4 | Implements the approved plan; one service at a time. |
| `/test-gcp <slug>` | 5 + 6 | Runs the artifact (emulator / sandbox) and the unit/integration tests. |
| `/review-gcp` | any | Runs `gcp-code-reviewer` over the current diff. |
| `/deploy-gcp <env>` | post-merge | Triggers the GitHub Actions deploy to the named GCP env. |

When in doubt, ask the developer which phase you are in.

---

## Specialized agents

Located under `.claude/agents/`. Delegate to these instead of doing everything yourself:

| Agent | Use it for |
|---|---|
| `gcp-planner` | Phase 1 — decomposing the ask into verifiable steps. |
| `gcp-architect` | Phase 2 — drawing the LLD in Excalidraw JSON. |
| `gcp-code-reviewer` | Reviewing diffs for correctness, IAM least-privilege, cost. |
| `gcp-unit-test-writer` | Pytest / unittest authoring with emulator-backed fixtures. |
| `gcp-deployer` | Driving GitHub Actions workflows that ship to GCP. |
| `github-actions-author` | Writing / updating `.github/workflows/*.yml`. |
| `gcs-engineer` | GCS buckets, objects, lifecycle rules, IAM. |
| `bigquery-engineer` | Datasets, tables, stored procedures, scheduled queries. |
| `cloud-run-engineer` | Cloud Run services / functions (Gen2), revisions, traffic. |
| `workflows-engineer` | Google Cloud Workflows YAML + connectors. |
| `scheduler-engineer` | Cloud Scheduler jobs + targets. |
| `pubsub-engineer` | Topics, subscriptions, dead-letter, schemas. |
| `k8s-engineer` | GKE deployments, services, Workload Identity. |

---

## Skills you MUST consult

Located under `.claude/skills/`. Consult before each phase:

- **`karpathy-guidelines`** — read before every coding action. Bias toward simplicity, surgical edits, explicit assumptions, verifiable goals.
- **`graphify`** — use **before reading any file >300 lines**. Build a symbol graph first; read only the slice you need. Saves tokens.
- **`gcp-research`** — fetch official `cloud.google.com` docs when planning or architecting. Cite the doc URL.
- **`excalidraw-lld`** — produce LLD diagrams as `.excalidraw` JSON (importable at excalidraw.com).
- Per-service authoring skills (`gcs-authoring`, `bigquery-stored-proc`, `cloud-run-function`, `workflows`, `cloud-scheduler`, `pubsub`, `k8s-deploy`) for hands-on templates.

---

## MCP connectors

See `.mcp.json` at the repo root. The defaults give you:

- **GitHub MCP** — repo, PR, issue access (use it instead of raw `gh` whenever possible).
- **Filesystem MCP** — scoped to this repo.
- **gcp-docs research** — fetches docs from `cloud.google.com` for the `gcp-research` skill.

Each developer enables them locally — nothing is auto-installed. See `docs/DEVELOPER_GUIDE.md`.

---

## Hooks (workflow enforcement)

Hooks in `.claude/settings.json` run on every session start and after edits:

- **SessionStart** — reminds you of the workflow and the current phase.
- **PreToolUse(Edit|Write)** — blocks edits under `src/`, `infra/`, `templates/**/deploy*` unless a plan + architecture file exist for the current slug.
- **PostToolUse(Edit|Write)** — reminds you to run `/test-gcp` before declaring done.

If a hook blocks you, **do not bypass it.** Go back to the missing phase.

---

## Repository layout

```
.claude/      agents, skills, slash commands, hooks, settings
.github/      CI + GCP deploy workflows
docs/         architecture, developer guide, workflow doc, LLD images
plans/        per-feature plan markdown files (one per slug)
templates/    runnable starter code for each GCP service
src/          developer's actual implementation goes here
tests/        unit + integration tests
```

---

## Conventions

- **Python ≥ 3.11** for all Cloud Functions / Cloud Run services.
- **Terraform** for any infra that should live longer than a sprint. Ad-hoc `gcloud` is fine for spikes only.
- **Service accounts**: one per workload, least-privilege, Workload Identity Federation for GitHub Actions (no JSON keys).
- **Naming**: `<env>-<domain>-<service>` (e.g. `dev-orders-ingest-fn`).
- **Region default**: `us-central1` unless the plan says otherwise.
- **Cost guardrail**: every plan must include a one-line cost estimate.

---

## When the developer says *"just do X quickly"*

Push back. Cite Karpathy guideline #1 ("Think Before Coding"): name what is unclear, propose the minimum plan, ask before proceeding. A 30-second plan saves a 30-minute rollback.

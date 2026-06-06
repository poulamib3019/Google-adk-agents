# Developer Guide

## 1. First-time setup

```bash
git clone https://github.com/poulamib3019/Google-adk-agents.git
cd Google-adk-agents
git checkout Data_engg_setup_with_gcp
```

Install tooling:

| Tool | Why |
|---|---|
| Python 3.12 | Cloud Run handlers + tests |
| `gcloud` CLI | local sanity checks (deploys go through Actions) |
| `bq`, `gsutil` | come with `gcloud` |
| Terraform 1.9+ | infra under `infra/` |
| `kustomize`, `kubeconform`, `kubectl` | K8s manifests |
| `ctags` (universal) | `graphify` skill |
| Claude Code | the agent harness |

## 2. Claude Code MCP setup

The repo ships an `.mcp.json` with five recommended servers. Run once per machine:

```bash
claude mcp install
```

Required env vars (export in your shell or use a tool like `direnv`):

| Variable | Used by | How to get |
|---|---|---|
| `GITHUB_PERSONAL_ACCESS_TOKEN` | `github` MCP | github.com → Settings → Developer settings → fine-grained token |
| `EXCALIDRAW_API_URL` | `excalidraw` MCP (optional) | leave blank to fall back to local `.excalidraw` files |

## 3. The workflow (every time)

```
plan → architect → APPROVE → code → execute → test → deploy
```

| Step | Command | Output |
|---|---|---|
| 1 | `/plan-gcp <ask>` | `plans/<slug>.md` (Status: draft) |
| 2 | `/architect-gcp <slug>` | `docs/architecture/<slug>.excalidraw` + `.md` |
| 3 | `/approve <slug>` | flips Status to `approved` |
| 4 | `/code-gcp <slug>` | `src/...`, `infra/...` |
| 5+6 | `/test-gcp <slug>` | `pytest` green |
| 7 | `/deploy-gcp dev <slug>` | GitHub Actions run |

The PreToolUse hook at `.claude/hooks/enforce_workflow.py` blocks edits under `src/` and `infra/` unless an approved plan + LLD exists. Override only with `CLAUDE_BYPASS_WORKFLOW=1` and only for genuine typo fixes.

## 4. Deploy

Deploys go through **`deploy-gcp.yml`** with Workload Identity Federation. No JSON keys.

Required repo secrets:

| Secret | Value |
|---|---|
| `GCP_WIF_PROVIDER` | `projects/<num>/locations/global/workloadIdentityPools/<pool>/providers/<prov>` |
| `GCP_DEPLOY_SA` | `gha-deployer@<project>.iam.gserviceaccount.com` |
| `GCP_PROJECT_ID` | target project ID |
| `GCP_REGION` | e.g. `us-central1` |
| `GKE_CLUSTER` | only if you deploy K8s |
| `ANTHROPIC_API_KEY` | for `code-review-bot.yml` (optional) |

Triggering a deploy:

```bash
gh workflow run deploy-gcp.yml \
  --ref Data_engg_setup_with_gcp \
  -f environment=dev \
  -f slug=<your-slug>
```

Or from inside Claude: `/deploy-gcp dev <slug>`.

## 5. Auto-commit on session end (global hook)

The auto-commit behavior is **global** — installed at `~/.claude/hooks/auto_commit.py` and registered in `~/.claude/settings.json`. It runs at the end of every Claude Code session in *any* git repo on this machine, not just this workspace.

Safety rules — **the hook fails safe, it skips rather than mis-commit**:

| Rule | Behavior |
|---|---|
| Working tree clean | Skip silently. |
| Branch is `main` or `master` | Skip — auto-commits go to feature branches only. Override with `CLAUDE_AUTO_COMMIT_DENY_BRANCHES=main,master,prod`. |
| Any changed file is `.env` / `.env.local` | Skip. |
| Any changed file contains a private key, GCP SA JSON, AWS key, GitHub PAT, or Anthropic key | Skip with a warning on stderr. |
| `CLAUDE_AUTO_COMMIT=0` in the shell | Skip. |
| Pre-commit hooks fail | Commit fails; nothing else happens. The hook **never** passes `--no-verify`. |

It **does not push**. Pushing is a separate, intentional action (`/deploy-gcp <env>` or `git push` by hand).

Disable per-session:

```bash
CLAUDE_AUTO_COMMIT=0 claude
```

Disable globally — remove the `SessionEnd` block from `~/.claude/settings.json`.

## 6. Troubleshooting

| Symptom | Fix |
|---|---|
| Hook blocks my edit | You're in `src/` or `infra/` without an approved plan. Run `/plan-gcp` first. |
| `deploy-gcp` validate step fails | Plan isn't `Status: approved` or LLD file is missing. |
| `code-review-bot` doesn't post | `ANTHROPIC_API_KEY` secret missing in repo settings. |
| MCP servers not loading | Run `claude mcp list`; check env vars; restart Claude. |

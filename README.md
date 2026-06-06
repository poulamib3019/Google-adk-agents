# gcp_project_with_claude_code

A **Claude Code workspace** for GCP data engineers. Drop a developer into this repo and they can author, review, and ship:

- GCS buckets, objects, and lifecycle rules
- BigQuery datasets, tables, and stored procedures
- Cloud Run services / functions (Gen2)
- Google Cloud Workflows
- Cloud Scheduler jobs
- Pub/Sub topics + subscriptions
- GKE / Kubernetes deployments

…through a strict, agent-driven workflow:

```
plan → architect (Excalidraw LLD) → approval → code → execute → unit test → GitHub Actions deploy
```

## Quick start

```bash
git clone https://github.com/poulamib3019/Google-adk-agents.git
cd Google-adk-agents
git checkout Data_engg_setup_with_gcp
claude    # open Claude Code in this folder
```

Then ask Claude something like:

> "I need to ingest a daily CSV from an S3 mirror into BigQuery, with a stored procedure that dedupes, and trigger it via Cloud Scheduler."

Claude will:

1. Run `/plan-gcp` → write `plans/<slug>.md`.
2. Run `/architect-gcp` → produce `docs/architecture/<slug>.excalidraw`.
3. Stop and ask you to approve.
4. Only then run `/code-gcp`, `/test-gcp`, and finally `/deploy-gcp dev`.

## What's in the box

| Path | Purpose |
|---|---|
| `CLAUDE.md` | The workflow contract. Read it. |
| `.claude/agents/` | 13 specialized agents (planner, architect, per-service engineers, reviewer, tester, deployer). |
| `.claude/skills/` | Authoring skills, plus `karpathy-guidelines` and `graphify` (token saver). |
| `.claude/commands/` | Slash commands that drive each workflow phase. |
| `.claude/hooks/` | Workflow-gating hooks (block code without plan + arch). |
| `.mcp.json` | Recommended MCP servers (GitHub, gcp-docs, filesystem). |
| `templates/` | Runnable starter code per service. |
| `.github/workflows/` | GitHub Actions for GCP deploy + PR review. |
| `docs/` | Developer guide, architecture, workflow detail. |

## MCP setup (per developer)

The repo declares MCP servers in `.mcp.json`. Run once per machine:

```bash
claude mcp install   # picks up .mcp.json
```

If you don't have credentials for GitHub MCP, follow the prompts. See [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md).

## Deploying to GCP

Deploys are GitHub-Actions-driven and use Workload Identity Federation — **no JSON service-account keys committed**. See:

- `.github/workflows/deploy-gcp.yml`
- `docs/DEVELOPER_GUIDE.md#deploy`

## Contributing

Open a PR against `Data_engg_setup_with_gcp`. The `code-review-bot` Action runs `gcp-code-reviewer` over the diff and posts inline comments.

## License

MIT.

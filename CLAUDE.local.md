# CLAUDE.local.md — Local Development Overrides

**This file is not committed.** Use it to configure your local development environment for Claude Code without affecting team settings.

## How to use

1. Create `CLAUDE.local.md` in the workspace root.
2. Override specific sections from `CLAUDE.md` that don't match your machine.
3. Claude Code reads this file and layers it on top of the main contract.

## Common overrides

### GCP Project ID

If you're testing against a different GCP project (personal sandbox, staging):

```markdown
## GCP Defaults (Local Override)

- **Project ID**: `my-sandbox-12345` (default: from `GCP_PROJECT_ID` secret)
- **Region**: `us-west1` (default: `us-central1`)
```

### Python Environment

If you use a virtual environment path that differs from team default:

```markdown
## Local Python Path

- **Venv**: `C:\Users\<you>\.venv\project-sandbox` (default: `.venv`)
- **Python version**: 3.12.4 (verify with `python --version`)
```

### Terraform Backend

If you're testing Terraform against a local state file:

```markdown
## Terraform (Local Override)

- **Backend**: Local file `infra/terraform.local.tfstate` (default: GCS remote backend)
- **Init**: `terraform -chdir=infra init -backend=false` (skip remote)
```

### GKE Cluster

If you deploy to a local KinD cluster instead of GKE:

```markdown
## Kubernetes (Local Override)

- **Cluster**: Local KinD (`kind-local`, context: `kind-kind`)
- **Region**: N/A (local only)
- **Namespace**: `claude-dev`
```

### Emulator Hosts

If your Pub/Sub or other emulators run on non-standard ports:

```markdown
## Emulator Hosts (Local Override)

- **Pub/Sub**: `localhost:8085` (default: `localhost:8085`)
- **Firestore**: `localhost:8081` (if used)
```

### Disabled MCP Servers

If you want to disable expensive MCP servers locally (e.g., gcp-cli which requires auth):

```markdown
## MCP Servers (Local Override)

Disable in `.claude/settings.local.json`:

```json
{
  "mcp": {
    "gcp-cli": { "disabled": true },
    "github": { "enabled": true }
  }
}
```
```

## Template structure

```markdown
# CLAUDE.local.md — [Your Name]'s Overrides

## GCP Configuration

- **Project ID**: `your-project`
- **Region**: `us-west1`
- **Service Account**: gha-deployer@your-project.iam.gserviceaccount.com

## Local Tools

- **Python venv**: `C:\Users\<you>\.venv\gcp-project`
- **Terraform backend**: Local (not remote)
- **kubectl context**: kind-kind

## Test Configuration

- **Pub/Sub emulator**: localhost:8085
- **BQ dataset suffix**: `_local_<username>`

## Disabled Features

- gcp-cli MCP (you don't need auth to read code)
```

## Security

- Never commit credentials, API keys, or project IDs in this file.
- If you're testing with real GCP resources, use a separate *personal sandbox* project.
- Add `CLAUDE.local.md` to `.gitignore` if it contains secrets (though best practice is: don't put secrets there at all).

## Synchronization with team

If the main `CLAUDE.md` changes, re-check your local overrides to ensure they're still compatible. The `.claude/hooks/session_start.py` will remind you if there are version mismatches.

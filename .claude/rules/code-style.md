# Code Style Guide

Conventions enforced across this workspace via Claude Code and pre-commit hooks.

## Python

- **Version**: 3.12+
- **Formatter**: `ruff format` (Black-compatible)
- **Linter**: `ruff check` with `E`, `F`, `I`, `W`, `B` rules
- **Type hints**: Mandatory on function signatures (`def foo(x: int) -> str:`)
- **Docstrings**: One-liner only unless hidden constraint or workaround; use conventional style (`"""purpose."""`)
- **Line length**: 100 chars (ruff default)
- **Imports**: Sorted by `isort` rules (stdlib, third-party, local)

## Terraform

- **Version**: 1.9+
- **Formatter**: `terraform fmt` (auto-applied in CI)
- **Validation**: `terraform validate` per directory (pre-commit)
- **Naming**: `snake_case` for resources, locals, variables
- **IAM**: Explicit `roles/` references; no wildcard `*` actions
- **Secrets**: Never hardcoded; use Terraform variables or GCP Secret Manager

## Kubernetes (YAML)

- **Tool**: `kustomize` (not Helm for monolithic configs)
- **Validation**: `kubeconform --strict` (pre-commit)
- **Images**: Pinned by digest (`image: gcr.io/...@sha256:...`), never `latest` or tags
- **Security**: Always set `securityContext.runAsNonRoot: true`, `readOnlyRootFilesystem: true`
- **Resources**: Mandatory `requests` and `limits` for CPU and memory

## SQL (BigQuery Stored Procedures)

- **Partition pruning**: Explicit in WHERE clause (not function-based)
- **Idempotency**: Use `MERGE` for upserts; audit rows logged to `ops.sp_runs`
- **Comments**: Include Purpose, Inputs, Outputs, Idempotency guarantee, Cost estimate header
- **No SELECT \***: Always explicit column lists

## JSON

- **Format**: Indent 2 spaces
- **Validation**: `jq . file.json` (linter runs in CI)
- **Secrets**: Never commit API keys, SA keys, or PATs

## General

- **Comments**: Only when WHY is non-obvious; never explain WHAT the code does
- **Naming**: `snake_case` for Python/Terraform, `camelCase` for JS/TypeScript
- **Removed code**: Delete it completely (no `# removed` comments or renamed `_vars`)
- **Unused imports**: Remove immediately if your change made them unused

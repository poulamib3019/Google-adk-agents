# Repository Architecture

This document describes how the **workspace itself** is wired up. (For per-feature architectures, see `docs/architecture/<slug>.md`.)

## Component map

```
                                    ┌─────────────────────────────┐
                                    │     Claude Code session     │
                                    └─────────────┬───────────────┘
                                                  │ reads CLAUDE.md
                              ┌───────────────────┼───────────────────┐
                              │                   │                   │
                       Slash commands      Specialized agents       Skills
                       (.claude/commands)  (.claude/agents)    (.claude/skills)
                              │                   │                   │
                              └─────────┬─────────┘                   │
                                        │                             │
                                        ▼                             ▼
                               PreToolUse hooks            Read-only references
                               (.claude/hooks)             (karpathy, graphify,
                                        │                  gcp-research, etc.)
                                        ▼
                            ┌───────────────────────┐
                            │  src/, infra/,        │
                            │  templates/, plans/   │
                            └───────────┬───────────┘
                                        │ commit + PR
                                        ▼
                            ┌───────────────────────┐
                            │   GitHub Actions      │
                            │  (ci-tests,           │
                            │   code-review-bot,    │
                            │   deploy-gcp)         │
                            └───────────┬───────────┘
                                        │ OIDC → WIF
                                        ▼
                            ┌───────────────────────┐
                            │     GCP project       │
                            │  (GCS, BQ, Run, ...)  │
                            └───────────────────────┘
```

## Key design choices

| Choice | Why |
|---|---|
| **Agents over a single CLAUDE.md** | Lets each service have its own opinions (defaults, IAM, naming) without bloating the root file. |
| **Skills are read-only references** | Skills do not mutate state; they tell the agent how to think. Cheaper context. |
| **Workflow enforced by hooks, not by trust** | A PreToolUse hook can refuse to let Claude edit `src/` without an approved plan. Trust + verify. |
| **Excalidraw, not Mermaid** | LLD diagrams need free-form node placement and IAM boundary rectangles. Mermaid would force us into stencils. |
| **GitHub-Actions-only deploy** | One audit trail. No `gcloud run deploy` from a developer laptop. |
| **WIF, not JSON keys** | Industry baseline for CI → GCP since 2022. |
| **`graphify` skill** | Pre-indexes the repo so Claude reads symbol slices instead of whole files. Saves tokens proportional to repo size. |

## Adding a new service

1. Author a new agent in `.claude/agents/<svc>-engineer.md`.
2. Author a skill in `.claude/skills/<svc>-authoring/SKILL.md` with the template paths.
3. Add `templates/<svc>/` with runnable starter code.
4. Extend `.github/workflows/deploy-gcp.yml` with a deploy step gated by `hashFiles('infra/<svc>/**')`.
5. Reference the new agent in `CLAUDE.md`.

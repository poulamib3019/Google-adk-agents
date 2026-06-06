# Workflow Reference

```
┌──────────┐   ┌────────────┐   ┌──────────┐   ┌────────┐   ┌─────────┐   ┌────────┐   ┌─────────┐
│  /plan   │ → │ /architect │ → │ /approve │ → │ /code  │ → │ /test   │ → │ /review │ → │ /deploy │
└──────────┘   └────────────┘   └──────────┘   └────────┘   └─────────┘   └────────┘   └─────────┘
   planner       architect       (developer)    per-svc    test-writer   reviewer       deployer
                                                engineers
```

## Phase responsibilities

| Phase | Owner | Output | Allowed to skip? |
|---|---|---|---|
| Plan | `gcp-planner` agent | `plans/<slug>.md` | Trivial typos only — and announce the skip. |
| Architect | `gcp-architect` agent | `docs/architecture/<slug>.excalidraw` + `.md` | Only if the plan touches a single existing service. |
| Approve | The developer (human) | `Status: approved` in the plan | Never. |
| Code | per-service engineer agents | `src/**`, `infra/**` | Never. |
| Execute | `gcp-unit-test-writer` | emulator-backed run + pytest | Never. |
| Unit test | `gcp-unit-test-writer` | green `pytest -x tests/` | Never. |
| Review | `gcp-code-reviewer` | inline PR comments | Auto-runs in `code-review-bot.yml`. |
| Deploy | `gcp-deployer` via Actions | Cloud Run / BQ / etc. updated in target env | Prod requires manual GH Environment approval. |

## Workflow violations and how they're caught

| Violation | Caught by | Effect |
|---|---|---|
| Editing `src/` without an approved plan | `.claude/hooks/enforce_workflow.py` (PreToolUse) | Tool call exits 2; message back to model. |
| Pushing without LLD | `deploy-gcp.yml` validate job | Deploy fails before any GCP API call. |
| `gcloud deploy` from laptop | `.claude/settings.json` `deny` rule | Tool call refused. |
| Committing JSON SA key | `.gitignore` glob `*-credentials.json` + reviewer Blocking finding | Doesn't enter the repo. |

## Bypass

The only sanctioned bypass is `CLAUDE_BYPASS_WORKFLOW=1` for genuine non-code edits (typo, doc tweak). It is **session-scoped** and must be set by the developer, not by Claude.

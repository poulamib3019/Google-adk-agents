---
description: Phases 5 + 6 — execute the artifact against the sandbox/emulators, then run unit + integration tests.
argument-hint: "<slug>"
---

You are at **Phase 5 (EXECUTE) + Phase 6 (UNIT TEST)** of the workspace workflow.

Steps:

1. Delegate to **`gcp-unit-test-writer`** to ensure tests exist under `tests/<service>/` for every new code path.
2. Start emulators where needed (Pub/Sub, GCS, etc.) — see the agent's docs for commands.
3. Run `pytest -x tests/` and report:
   - Total / passed / failed / skipped.
   - For any failure: file:line, error, suggested fix (don't auto-fix).
4. For services without local emulators (BigQuery, Workflows), execute against the **dev project** sandbox dataset:
   - `bq query --dry_run --use_legacy_sql=false < infra/bigquery/<dataset>/sp_<name>.sql` (dry run first)
   - `gcloud workflows run <wf-name> --data='{...}' --location=us-central1`
5. If all pass:
   - Update `plans/$ARGUMENTS.md`: `Status: approved` → `Status: implemented`.
   - Tell the developer: **"All green. Open a PR; merge to `Data_engg_setup_with_gcp` will trigger `/deploy-gcp dev`."**
6. If tests fail, **stop**. Report the failures. Do not declare done.

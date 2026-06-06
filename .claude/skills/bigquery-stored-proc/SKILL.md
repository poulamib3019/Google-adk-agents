---
name: bigquery-stored-proc
description: Author idempotent BigQuery stored procedures, scripts, and scheduled queries. Use when the plan calls for BQ logic that needs to be re-runnable, parameterized, and version-controlled.
---

# bigquery-stored-proc

## Skeleton (copy from `templates/bigquery/sql/example_stored_procedure.sql`)

```sql
-- Purpose: <one line>
-- Inputs:  <list>
-- Outputs: <list>
-- Idempotency: re-running with the same inputs produces the same outputs.
-- Cost (p50 / p95): <bytes> / <bytes>  — verified <YYYY-MM-DD>

CREATE OR REPLACE PROCEDURE `${project}.${dataset}.sp_<name>`(
  IN run_date DATE
)
BEGIN
  DECLARE row_count INT64;

  MERGE `${project}.${dataset}.target` T
  USING (
    SELECT ...
    FROM `${project}.${dataset}.source`
    WHERE _PARTITIONDATE = run_date     -- partition pruning, mandatory
  ) S
  ON T.id = S.id
  WHEN MATCHED AND T.updated_at < S.updated_at THEN UPDATE SET ...
  WHEN NOT MATCHED THEN INSERT (...) VALUES (...);

  SET row_count = @@row_count;
  -- Audit log
  INSERT `${project}.ops.sp_runs` (sp, run_date, rows, ts)
  VALUES ('sp_<name>', run_date, row_count, CURRENT_TIMESTAMP());
END;
```

## Rules

- **Always `CREATE OR REPLACE`** — never plain `CREATE`.
- **No `SELECT *`** in production paths.
- **Partition pruning** on every scan against a partitioned table.
- **One transactional unit** per SP. If you need cross-table consistency, wrap in `BEGIN TRANSACTION; ... COMMIT TRANSACTION;`.
- **Audit log row** in `${project}.ops.sp_runs` for every run.

## Deploying

Use the `bq` CLI from the deploy GitHub Action:

```bash
bq query --use_legacy_sql=false --project_id="$PROJECT" \
  --parameter="dataset:STRING:$DATASET" < sp_<name>.sql
```

## Hard rules

- The deploy job **archives** the prior version of the SP to `infra/bigquery/<dataset>/_archive/sp_<name>_v<n-1>.sql` before applying the new one. This is your rollback.
- Cost estimate is mandatory in the SQL header comment.
- Cite: https://cloud.google.com/bigquery/docs/procedures

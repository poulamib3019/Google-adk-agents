-- Purpose: Dedupe daily landings and merge into the curated table.
-- Inputs:  run_date DATE
-- Outputs: rows in ${project}.${dataset}.orders_curated
-- Idempotency: re-running with the same run_date produces the same outputs.
-- Cost (p50 / p95): TODO bytes / TODO bytes — verify with bq query --dry_run.

CREATE OR REPLACE PROCEDURE `${project}.${dataset}.sp_dedupe_orders`(IN run_date DATE)
BEGIN
  DECLARE row_count INT64;

  MERGE `${project}.${dataset}.orders_curated` T
  USING (
    SELECT
      order_id,
      customer_id,
      total_cents,
      ARRAY_AGG(STRUCT(updated_at, src_payload) ORDER BY updated_at DESC LIMIT 1)[OFFSET(0)].src_payload AS src_payload,
      MAX(updated_at) AS updated_at
    FROM `${project}.${dataset}.orders_raw`
    WHERE _PARTITIONDATE = run_date
    GROUP BY order_id, customer_id, total_cents
  ) S
  ON T.order_id = S.order_id
  WHEN MATCHED AND T.updated_at < S.updated_at THEN UPDATE SET
      customer_id = S.customer_id,
      total_cents = S.total_cents,
      src_payload = S.src_payload,
      updated_at  = S.updated_at
  WHEN NOT MATCHED THEN INSERT (order_id, customer_id, total_cents, src_payload, updated_at)
    VALUES (S.order_id, S.customer_id, S.total_cents, S.src_payload, S.updated_at);

  SET row_count = @@row_count;

  INSERT `${project}.ops.sp_runs` (sp, run_date, rows, ts)
  VALUES ('sp_dedupe_orders', run_date, row_count, CURRENT_TIMESTAMP());
END;

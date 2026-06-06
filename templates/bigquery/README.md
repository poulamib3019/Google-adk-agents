# BigQuery template

- `sql/example_stored_procedure.sql` — idempotent MERGE-based SP with audit row.

Copy into `infra/bigquery/<dataset>/sp_<name>.sql` and adjust column names. The deploy workflow archives the previous version to `_archive/` before applying.

---
name: workflows
description: Author Google Cloud Workflows YAML. Use when the plan needs <30-step orchestration with branching, retries, and typed GCP connectors. Provides the YAML skeleton and the connector index.
---

# workflows

## Skeleton (copy from `templates/workflows/workflow.yaml`)

```yaml
main:
  params: [args]
  steps:
    - init:
        assign:
          - project: ${args.project}
          - dataset: ${args.dataset}
          - run_date: ${args.run_date}

    - call_sp:
        call: googleapis.bigquery.v2.jobs.query
        args:
          projectId: ${project}
          body:
            query: ${"CALL `" + project + "." + dataset + ".sp_dedupe`(DATE '" + run_date + "')"}
            useLegacySql: false
        retry: ${http.default_retry}
        result: bq_result

    - branch_on_rows:
        switch:
          - condition: ${int(bq_result.totalRows) == 0}
            next: emit_empty
        next: emit_summary

    - emit_summary:
        call: googleapis.pubsub.v1.projects.topics.publish
        args:
          topic: ${"projects/" + project + "/topics/dedupe-done"}
          body:
            messages:
              - data: ${base64.encode(json.encode({"rows": bq_result.totalRows, "date": run_date}))}
        next: end

    - emit_empty:
        call: sys.log
        args: { text: "no rows for ${run_date}", severity: WARNING }
        next: end
```

## Connector index — common ones

| Connector | Use for |
|---|---|
| `googleapis.bigquery.v2.jobs.query` | Run any SQL or `CALL` stored proc |
| `googleapis.bigquery.v2.jobs.insert` | Long-running query / load job (returns immediately, then poll) |
| `googleapis.pubsub.v1.projects.topics.publish` | Emit Pub/Sub message |
| `googleapis.storage.v1.objects.get` | Download GCS object |
| `googleapis.storage.v1.objects.insert` | Upload GCS object |
| `googleapis.cloudscheduler.v1.projects.locations.jobs.run` | Force-run a Scheduler job |
| `http.post` / `http.get` | Last resort. Prefer the typed connector if one exists. |

Full list: https://cloud.google.com/workflows/docs/reference/googleapis

## Retry idioms

```yaml
retry:
  predicate: ${http.default_retry_predicate}
  max_retries: 5
  backoff: { initial_delay: 2, multiplier: 2, max_delay: 60 }
```

## Hard rules

- No literal project IDs in the YAML — pass via `params`.
- Every connector call has a `retry:` clause.
- Use `try/except` blocks for steps that may fail in expected ways.
- Cite: https://cloud.google.com/workflows/docs/reference/syntax

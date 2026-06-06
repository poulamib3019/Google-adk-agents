---
name: gcp-research
description: Researcher skill for fetching authoritative Google Cloud documentation. Use BEFORE planning or architecting any GCP work, and whenever you need to verify a quota, IAM role name, API surface, or pricing detail. Cite the doc URL in your output.
---

# gcp-research

Stop hallucinating GCP behavior. Fetch the doc, cite the URL.

## When to invoke

- **Planning phase**: confirm service limits, regional availability, GA status.
- **Architecture phase**: confirm topology constraints (e.g. Workflows YAML connector list, Pub/Sub push auth requirements).
- **Code review**: verify IAM role names and what they grant.
- **Anytime you're about to write a flag or field name** you haven't used in the last week.

## How to fetch

Two routes, in order of preference:

1. **`gcp-docs` MCP server** (configured in `.mcp.json`) — exposes a `fetch` tool restricted to `cloud.google.com` and `googleapis.com`. Use this when available.
2. **`WebFetch` tool** — pass the `cloud.google.com` URL directly. Strip tracking params.

## Doc map (start here)

| Topic | Canonical URL |
|---|---|
| GCS | https://cloud.google.com/storage/docs |
| BigQuery | https://cloud.google.com/bigquery/docs |
| BQ stored procs | https://cloud.google.com/bigquery/docs/procedures |
| Cloud Run | https://cloud.google.com/run/docs |
| Cloud Functions Gen2 | https://cloud.google.com/functions/docs/concepts/version-comparison |
| Workflows | https://cloud.google.com/workflows/docs |
| Workflows connectors | https://cloud.google.com/workflows/docs/reference/googleapis |
| Cloud Scheduler | https://cloud.google.com/scheduler/docs |
| Pub/Sub | https://cloud.google.com/pubsub/docs |
| GKE | https://cloud.google.com/kubernetes-engine/docs |
| IAM roles ref | https://cloud.google.com/iam/docs/understanding-roles |
| WIF for GitHub | https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines |
| Pricing root | https://cloud.google.com/pricing |

## How to cite

Inline footnote style:

> Cloud Run Gen2 supports up to 1000 concurrent requests per instance. [^1]
>
> [^1]: https://cloud.google.com/run/docs/about-instance-autoscaling

In `plans/<slug>.md` and `docs/architecture/<slug>.md`, every non-trivial claim has a URL footnote.

## Anti-hallucination checklist

Before quoting a number, role name, or YAML key, confirm:

- [ ] The URL is on `cloud.google.com` (not stackoverflow, not a blog).
- [ ] The page header says **GA** (not Preview, unless plan accepts it).
- [ ] The "Last reviewed" / "Last updated" date is < 12 months old, or you've explicitly noted it might be stale.
- [ ] The role name is from the **IAM reference**, not a tutorial.

## Hard rules

- **Karpathy guideline #1**: if the doc contradicts your prior, the doc wins. Update your output.
- If the docs disagree across pages, surface the conflict to the developer instead of picking silently.
- For pricing, fetch the live page **on the day of the plan** — pricing changes.

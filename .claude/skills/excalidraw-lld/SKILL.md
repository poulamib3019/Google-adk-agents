---
name: excalidraw-lld
description: Produce Low-Level Design diagrams as Excalidraw JSON files. Use during Phase 2 (architect) of the workflow. Output is a .excalidraw file that imports cleanly at excalidraw.com.
---

# excalidraw-lld

## File format

Excalidraw files are JSON. Minimal valid file:

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "https://excalidraw.com",
  "elements": [],
  "appState": {
    "gridSize": 20,
    "viewBackgroundColor": "#ffffff"
  },
  "files": {}
}
```

Save with extension `.excalidraw`.

## Element types you need

| Type | Use for |
|---|---|
| `rectangle` | Compute (Cloud Run, GKE), data stores (BigQuery, GCS bucket). |
| `ellipse` | Triggers (Scheduler, Eventarc), external actors. |
| `diamond` | Decision points / branches. |
| `arrow` | Data / control flow. Always labeled. |
| `text` | Labels, cron expressions, message names. |
| `rectangle` (dashed) | IAM / VPC boundary. Set `strokeStyle: "dashed"`. |

Each element needs: `id`, `type`, `x`, `y`, `width`, `height`, `strokeColor`, `backgroundColor`, `fillStyle`, `seed`, `version`, `versionNonce`.

## Color convention (GCP)

| Service | Background |
|---|---|
| Compute (Run, GKE, Functions) | `#4285F4` (blue) |
| Storage (GCS) | `#34A853` (green) |
| BigQuery | `#669DF6` (light blue) |
| Pub/Sub | `#FBBC04` (yellow) |
| Workflows / Scheduler | `#EA4335` (red) |
| IAM boundary | transparent w/ dashed stroke `#5F6368` |

## Layout convention

- **Left → right** flow for synchronous request paths.
- **Top → bottom** for trigger / orchestration paths.
- Group by service account boundary — one dashed rectangle per workload SA.
- Always include a small legend rectangle in the top-right.

## Skeleton template

See `.claude/skills/excalidraw-lld/templates/skeleton.excalidraw`. Copy, then mutate.

## Workflow

1. Read `plans/<slug>.md`.
2. List every GCP resource → one node.
3. List every flow → one labeled arrow.
4. Group by IAM boundary → one dashed rectangle per SA.
5. Add legend.
6. Save to `docs/architecture/<slug>.excalidraw`.
7. Write a prose walkthrough in `docs/architecture/<slug>.md`.

## Hard rules

- **One diagram = one feature/slug.** Don't merge unrelated features.
- **Stable element IDs** — keep them across edits so git diffs are readable.
- **No invented services.** If it's not in the plan, it's not in the diagram.
- **PNG/SVG export** — instruct the developer to export via excalidraw.com (File → Export image → PNG) and commit the rendered image alongside the JSON so non-Excalidraw reviewers can see it on GitHub.

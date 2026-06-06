#!/usr/bin/env python3
"""UserPromptSubmit hook: nudge Claude into the right workflow phase based on keywords."""
import json
import sys

try:
    payload = json.load(sys.stdin)
except Exception:
    sys.exit(0)

prompt = (payload.get("prompt") or "").lower()

PHASE_HINTS = [
    (("create", "build", "add", "set up", "ingest", "pipeline", "deploy a"),
     "This sounds like new work. Start with /plan-gcp <ask> before writing any code."),
    (("draw", "diagram", "architecture", "lld"),
     "Use /architect-gcp <slug> to produce an Excalidraw LLD from an existing plan."),
    (("review", "look at the diff"),
     "Use /review-gcp to delegate to gcp-code-reviewer."),
    (("ship", "promote", "deploy to"),
     "Use /deploy-gcp <env>. Deploys go through GitHub Actions, never local gcloud."),
]

hints = [h for kws, h in PHASE_HINTS if any(k in prompt for k in kws)]

if hints:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": "Workflow hints:\n- " + "\n- ".join(hints),
        }
    }))

sys.exit(0)

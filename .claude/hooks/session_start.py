#!/usr/bin/env python3
"""SessionStart hook: print the workflow contract so Claude can't forget."""
import json
import sys

CONTRACT = """
You are in gcp_project_with_claude_code. The workflow is non-negotiable:

  plan -> architect -> APPROVAL -> code -> execute -> unit test -> deploy

Slash commands: /plan-gcp, /architect-gcp, /approve, /code-gcp, /test-gcp, /deploy-gcp, /review-gcp

Read CLAUDE.md before responding. Consult karpathy-guidelines before coding.
Use graphify before reading any file >300 lines.
""".strip()

print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "SessionStart",
        "additionalContext": CONTRACT,
    }
}))
sys.exit(0)

#!/usr/bin/env python3
"""PostToolUse hook: after an Edit/Write under src/ or infra/, remind Claude to test."""
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

try:
    payload = json.load(sys.stdin)
except Exception:
    sys.exit(0)

tin = payload.get("tool_input") or {}
fp = tin.get("file_path") or tin.get("path") or ""

if not fp:
    sys.exit(0)

try:
    rel = os.path.relpath(fp, REPO).replace("\\", "/")
except ValueError:
    rel = fp

if rel.startswith(("src/", "infra/", "templates/")):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": (
                f"You just edited `{rel}`. Karpathy guideline #4: define and run a "
                f"verifiable test before declaring done. Use /test-gcp <slug>."
            ),
        }
    }))

sys.exit(0)

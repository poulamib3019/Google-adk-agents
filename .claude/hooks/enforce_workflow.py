#!/usr/bin/env python3
"""PreToolUse hook (Edit/Write/MultiEdit): block code edits if there is no
matching plan + architecture file for the work being done.

Heuristic:
  - If the edit target lives under src/, infra/, or templates/*/deploy*, we
    require *at least one* plans/*.md with Status: approved AND at least one
    docs/architecture/*.excalidraw.
  - We don't try to match the specific slug; that's the developer's job.
    This is a safety net, not a tracker.

Exit 2 -> block. Exit 0 -> allow.
"""
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GUARDED_PREFIXES = ("src/", "infra/")
GUARDED_GLOBS = ("templates/", )  # only block when developer edits template deploy files

def is_guarded(rel: str) -> bool:
    rel = rel.replace("\\", "/")
    if any(rel.startswith(p) for p in GUARDED_PREFIXES):
        return True
    if rel.startswith("templates/") and "deploy" in rel.lower():
        return True
    return False

def has_approved_plan() -> bool:
    plans_dir = REPO / "plans"
    if not plans_dir.exists():
        return False
    for p in plans_dir.glob("*.md"):
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:
            continue
        if re.search(r"^\s*-?\s*\*\*Status:\*\*\s*approved", text, re.I | re.M):
            return True
        if re.search(r"^\s*Status:\s*approved", text, re.I | re.M):
            return True
    return False

def has_architecture() -> bool:
    arch = REPO / "docs" / "architecture"
    return arch.exists() and any(arch.glob("*.excalidraw"))

def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    tool = payload.get("tool_name", "")
    if tool not in ("Edit", "Write", "MultiEdit"):
        return 0

    tin = payload.get("tool_input") or {}
    fp = tin.get("file_path") or tin.get("path") or ""
    if not fp:
        return 0

    try:
        rel = os.path.relpath(fp, REPO).replace("\\", "/")
    except ValueError:
        rel = fp

    if not is_guarded(rel):
        return 0

    if has_approved_plan() and has_architecture():
        return 0

    msg = (
        f"BLOCKED by enforce_workflow.py.\n"
        f"You are editing `{rel}` which is guarded by the workspace workflow.\n"
        f"No approved plan + LLD pair was found under plans/ and docs/architecture/.\n"
        f"Run /plan-gcp, then /architect-gcp, then /approve <slug> before coding.\n"
        f"If this is genuinely an exception (typo fix, doc tweak), tell the developer "
        f"and have them set CLAUDE_BYPASS_WORKFLOW=1 in their shell for this session."
    )

    if os.environ.get("CLAUDE_BYPASS_WORKFLOW") == "1":
        return 0

    # Exit 2 + stderr blocks the tool call and feeds the message back to the model.
    print(msg, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

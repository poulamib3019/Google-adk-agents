#!/usr/bin/env python3
"""SessionEnd hook: auto-commit the dirty working tree when a Claude session ends.

Safety rules (fail-safe — skip rather than mis-commit):
  - Skip if the cwd is not a git repo.
  - Skip if the working tree is clean.
  - Skip if HEAD is on a protected branch
    (default: main, master — override via CLAUDE_AUTO_COMMIT_DENY_BRANCHES).
  - Skip if any changed file name matches .env / .env.local.
  - Skip if any changed file contains a recognizable secret pattern
    (private keys, GCP SA JSON, AWS access keys, GitHub PATs).
  - Skip if the developer sets CLAUDE_AUTO_COMMIT=0.

Always runs pre-commit hooks (never passes --no-verify).
Never pushes — pushing is a separate, intentional action.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH |)PRIVATE KEY-----"),
    re.compile(r'"private_key"\s*:\s*"-----BEGIN'),          # GCP SA JSON
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),                     # AWS access key
    re.compile(r"\bghp_[A-Za-z0-9]{36}\b"),                  # GitHub PAT (classic)
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{82}\b"),          # GitHub PAT (fine-grained)
    re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b"),            # Anthropic API key
]

SECRET_FILE_NAMES = {".env", ".env.local"}
LOG_PREFIX = "[auto-commit]"


def run(cmd, cwd, check=True):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=check)


def log(msg: str) -> None:
    sys.stderr.write(f"{LOG_PREFIX} {msg}\n")


def main() -> int:
    if os.environ.get("CLAUDE_AUTO_COMMIT") == "0":
        return 0

    try:
        payload = json.load(sys.stdin)
    except Exception:
        payload = {}

    project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()

    try:
        repo = run(["git", "rev-parse", "--show-toplevel"], cwd=project_dir).stdout.strip()
    except subprocess.CalledProcessError:
        return 0  # not a git repo

    status = run(["git", "status", "--porcelain"], cwd=repo).stdout
    if not status.strip():
        return 0

    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=repo).stdout.strip()
    deny_raw = os.environ.get("CLAUDE_AUTO_COMMIT_DENY_BRANCHES", "main,master")
    deny = {b.strip() for b in deny_raw.split(",") if b.strip()}
    if branch in deny:
        log(f"skipped: on protected branch '{branch}'")
        return 0

    # status --porcelain line looks like: "XY path" or "XY old -> new"
    changed = []
    for line in status.splitlines():
        if not line.strip():
            continue
        rest = line[3:]
        rel = rest.split(" -> ", 1)[-1].strip().strip('"')
        changed.append(rel)

    for rel in changed:
        name = Path(rel).name
        if name in SECRET_FILE_NAMES:
            log(f"skipped: '{rel}' is a secrets file (.env*)")
            return 0
        abs_path = Path(repo) / rel
        if not abs_path.is_file():
            continue
        try:
            text = abs_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                log(f"skipped: possible secret detected in '{rel}'")
                return 0

    reason = payload.get("reason") or "session-end"
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    file_lines = "\n".join(f"  {l}" for l in status.strip().splitlines()[:25])
    extra = "" if len(status.strip().splitlines()) <= 25 else f"\n  ... and {len(status.strip().splitlines()) - 25} more"
    msg = (
        f"chore: auto-commit at session end ({ts})\n\n"
        f"Reason: {reason}\n"
        f"Branch: {branch}\n\n"
        f"Changes:\n{file_lines}{extra}\n\n"
        f"This commit was created by .claude/hooks/auto_commit.py.\n"
        f"Set CLAUDE_AUTO_COMMIT=0 in the shell to disable.\n"
    )

    try:
        run(["git", "add", "-A"], cwd=repo)
        run(["git", "commit", "-m", msg], cwd=repo)
    except subprocess.CalledProcessError as e:
        log(f"git failed: {e.stderr.strip() or e.stdout.strip()}")
        return 0

    log(f"committed dirty tree on branch '{branch}'")
    return 0


if __name__ == "__main__":
    sys.exit(main())

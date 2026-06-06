---
description: Run gcp-code-reviewer over the current diff and post a structured review.
argument-hint: "[base-branch]"
---

Run a code review of the current diff.

1. If `$ARGUMENTS` is set, use it as the base branch. Otherwise default to `origin/Data_engg_setup_with_gcp`.
2. Delegate to the **`gcp-code-reviewer`** agent.
3. Print the review markdown.
4. If running inside the `code-review-bot` GitHub Action, also post inline comments via `gh pr review --comment`.

**Do not** auto-apply fixes. The reviewer reports; the developer (or `gcp-deployer`) edits.

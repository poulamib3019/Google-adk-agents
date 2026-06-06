---
description: Trigger the deploy-gcp.yml GitHub Action for the named environment.
argument-hint: "<env> [slug]"
---

You are starting a **post-merge deploy** via GitHub Actions.

Parse `$ARGUMENTS` as `<env> [slug]`. `env` is one of `dev | staging | prod`.

Delegate to the **`gcp-deployer`** agent. It will:

1. Verify preconditions (merged, CI green, plan approved).
2. Run:
   ```bash
   gh workflow run deploy-gcp.yml \
     --ref Data_engg_setup_with_gcp \
     -f environment=<env> \
     -f slug=<slug>
   ```
3. Watch the run with `gh run watch`.
4. Report the run ID, URL, and final state.

**Prod requires manual approval inside the Action** (configured via GitHub Environments). The deployer never bypasses that.

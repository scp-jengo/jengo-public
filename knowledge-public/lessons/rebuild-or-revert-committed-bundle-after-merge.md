---
title: Rebuild or revert a committed build bundle after resolving a merge conflict
type: lesson
tags: [engineering, review, process]
---

# Rebuild or revert a committed build bundle after resolving a merge conflict

In a repo that commits its frontend build output, every build produces new content hashes even when nothing changed. After resolving a merge conflict, whether to commit or revert the regenerated bundle depends on whether the merged-in commits touched frontend source, not on a precedent from an earlier merge ("revert, unrelated churn").

Procedure:
1. List the files the merged-in commits changed (`gh api repos/<o>/<r>/compare/<base>...<other> --jq '.files'`).
2. If any frontend source feeding the bundle changed, the old bundle is stale: commit the rebuild.
3. If only backend or unrelated files changed, the new hash is tool churn: revert it (`git checkout -- <bundle-path>`).

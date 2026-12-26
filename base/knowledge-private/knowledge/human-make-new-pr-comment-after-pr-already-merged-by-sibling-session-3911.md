# Human "make a new PR against develop and merge there" arrived 4 days after the PR was already merged (task 3911)

**Date:** 2026-09-30 | **Task:** 3911 (shared X-Api-Key middleware) | **Dispatch:** TODO

## What happened
- 2026-09-24: review pass merged Hazina #318 and iam-system #127 to develop, left <github-org>/jengo-mcp #7 unmerged
  ("base is main, I never merge to main") and moved the task to `feedback`.
- 2026-09-26: a DIFFERENT session (working the sibling 3919/#6 conflict) pushed commit `3a8d55f "resolve conflict with main
  after Vault MCP tool merge [3911]"` to #7's branch and merged #7 into main (merge 229e22e). It posted nothing on task 3911.
- 2026-09-30: the owner commented on 3911 "can you make a new pr against develop and merge there" - written against the stale
  review comment, and the task flipped `feedback` -> `todo`.

## Why it is a trap
- The human comment reads as a fresh requirement, and the HUMAN-TESTING-FAILED-AFTER-MERGE rule says a post-merge human
  comment voids "already merged" short-circuits. But that rule assumes the human looked at the deployed result. Here the
  human was reacting to an old agent comment, not to the current repo state.
- jengo-mcp has NO `develop` branch (main only), so the literal request is not executable: a "new PR against develop" would
  be empty (everything is already on main), and creating `develop` would fork a second trunk for no benefit.
- The ticket's own comment thread had no record of the merge (sibling session tagged only the commit message), so a
  comments-only Step 0 shows "jengo-mcp left for the owner" as still true.

## What worked
1. `gh pr list --state all` per repo (right PAT per owner: <ci-account> = vault, owner = vault) -> all 3 PRs MERGED.
2. Verified the merged trunk, not just the merge flag: throwaway detached worktree of jengo-mcp main (after #6, #7, #8), sibling
   `C:\projects\hazina` already at develop -> `dotnet test` 57/57; Hazina develop has the module, IAM develop lost the old middleware.
3. Did NOT create a develop branch or an empty PR; posted one comment stating the premise mismatch + offering the develop
   branch if that is what was meant, moved to `testing` (human tail = IAM ALTER TABLEs + Vault config + live curl).

## Reuse
- When a human asks for a PR/merge action on an old "left for X" comment, check each PR's live state in EVERY repo first;
  a sibling session may have merged it with no comment on this task. `git log --all --grep <taskId>` on the repo shows it.
- Answer a stale-premise instruction by showing the current state and offering the literal alternative - don't execute
  repo-structure changes (new long-lived branches) unasked just to satisfy the wording.

Related: [[merged-pr-id-sweep-missing-from-todo-pr-search]], [[jengo-mcp-merged-pr-not-deployed-plus-therealm-dns-outage-3166]]

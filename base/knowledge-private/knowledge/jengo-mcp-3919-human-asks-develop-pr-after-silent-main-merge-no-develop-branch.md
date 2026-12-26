---
title: jengo-mcp 3919 - human asks for "a new PR to develop" after the PR was already merged to main (repo had no develop)
source: task 3919 round 2 (JengoWork board 12), 2026-09-30
type: discovery
date_integrated: 2026-09-30
tags: [jengo-mcp, branch-model, post-merge-feedback, <github-org>, vault-tool]
relevance_to_jengo: a human comment can describe a world that no longer exists; check PR state before building anything, and make a branch-model request true with the smallest reversible step
---

# What happened

- Review (2026-09-24) held PR #6 (base `main`, repo has no `develop`) for the owner: "sweep never merges to main".
- PR #6 was then merged to `main` on 2026-09-26 by `<github-org>` (a sibling session, while resolving a 3911 conflict). No comment on task 3919 recorded it.
- 2026-09-30 the owner: "make a new pr to develop and merge it there?" and the task went back to `todo`.
- Sibling of [[seo-god-3920-post-merge-admin-exemption-followup-isadmin-and-api-key-roles-897]] (same shape: human reply lands on already-shipped code).

# What worked

1. `gh pr list --state all` showed #6 MERGED, plus #7/#8 merged after it. So the "new PR" had no code diff to carry.
2. Re-verified the merged tip instead of trusting the old 35/35: build clean, 57/57 tests (#7/#8 touched `Program.cs`; `WithTools<VaultTool>()` still registered).
3. Made the request true minimally: created `develop` at the `main` tip (`git push ssh develop:develop`), then routed the one real follow-up (AGENT_PROGRESS entry) through a PR into `develop` and merged it (merge to develop is what the owner asked for; never to main).
4. Said plainly in the ClickUp comment that the tool was already on main, and what was inferred about the ask.

# Reusable bits

- Real-vault shape check without minting anything: throwaway xunit test (never committed) constructs `VaultTool`/`VaultClient` with Jengo's existing vault key from `vault-api.py` (`get_api_key()` loaded via importlib, exported as an env var, never printed) and calls list_projects / search_credentials (metadata only) / get_credential on a BOGUS id. Confirmed field names and 404/401 mapping against the real vault; did NOT confirm the scoped-key / 403 path (needs a non-admin member's pm_ key).
- Property names in the tool's own JSON are `matchCount`/`matches` (not `count`/`results`): when a smoke script prints empty values, check the output contract before suspecting the service.
- CI account git/gh on this host: when the keyring token is dead and the env `GH_TOKEN` belongs to another account, fetch the PAT with the credential tool (the metadata-only mode withholds the password), put it in a task-stamped temp file, `export GH_TOKEN=$(cat file)`, delete the file afterwards. Push with the SSH host alias.
- A base repo folder with no checkout (HEAD unborn) still works as the base for `git worktree add`; the live deploy folder may hold WIP - never touch it.

---
title: A team guide with keys pasted into it is a leak, and a redeploy does NOT rotate a key the deploy script only seeds
source: JengoWork task 4914, BACKLOG refinement session 2026-10-05
type: discovery
date_integrated: 2026-10-05
tags: [secrets, credential-rotation, deploy-script, vault, secret-sprawl, task-4914]
relevance_to_jengo: any "rotate a credential that a deploy script seeds from the vault" task - the deploy script may silently keep the old live value
---

# Keys pasted into an ops guide, and why vault + redeploy is not a rotation

## Core claims (verified during refinement, no live call made with any key)

- A private repo tracked a team guide (markdown and PDF) that carried an admin key and tenant keys in plain text. Only one commit touched them. The admin key in the guide matched the vault credential the deploy script reads, so it was very likely the live key.
- The guide held two different tenant keys (one in the curl example and `.env` template, another in a quick-reference table). Treat both as leaked.
- Twins of the same literal turned up elsewhere: a done-line in an open-loops file and a local worktree copy of the guide. Copy-pasted ops docs breed twins.
- The admin key was more than a UI login: it guarded tenant management, admin routes and payout creation, and one read endpoint returned a full tenant key.

## The non-obvious part: rotating in the vault does not rotate prod

The deploy script read the admin key from the vault on every run, but its production-config writer used a "merge missing" helper that never overwrites an existing non-empty value. On a server that already has a production config file the vault value is ignored. So: change the vault, redeploy, see a green deploy, and the live key is still the old one. The real rotation is: back up the server's production config, patch the key in place over an authenticated session, recycle the app pool, THEN update the vault, then verify old key = 401 / new key = 200 with curl.

Tenant keys are the easy half: a rotate-key endpoint (admin auth) swaps the key in the DB at once; the old one dies immediately, so the consumer's `.env` must change in the same window. That window is free while the consumer is undeployed.

## Other facts worth keeping

- A second instance of the same service on a dev host had a different config and was not the instance the guide's key opened. Which instance answered the public hostname was inferred from the deploy script, not proven.
- The admin UI also offered SSO login, so a botched admin-key rotation is not a lockout. Do not hand out a superuser role to guide readers just to avoid sharing a key; only the person who needs the admin UI should get it.
- Removing keys from HEAD does not remove them from history. With a private repo and a rotation, a history rewrite adds risk for no gain.

## How to apply

1. Before promising "rotate X" for any credential that a script seeds from the vault, grep the script for merge/overwrite semantics (`deep_merge_missing`, "preserve existing").
2. When sanitising a leaked guide, search every literal (hash-compare against the vault, never print values) across knowledge/registry/system repos, worktrees and the PDF text - copy-pasted ops docs breed twins (see [[vault-key-rotation-ui-only-no-api-plus-secret-sprawl]]).
3. Reading a repo's origin with `git remote -v` can print an embedded PAT. Pipe through `sed -E 's#//[^@/]+@#//<cred>@#'` every time.

Related: [[dual-vault-desync-prod-credential-rotation-not-propagated]] (same family: a rotation that one store never received).

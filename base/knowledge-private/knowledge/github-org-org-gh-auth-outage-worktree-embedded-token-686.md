---
title: Org GitHub CLI auth outage - diagnose in the right order (keyring, vault credential, existing checkouts) and never paste a live token into notes
source: JengoWork task 686 (board 11, Jengo Desktop) and later review/implementation dispatches, 2026-08-26 to 2026-09-30
type: pattern
date_integrated: 2026-08-26
tags: [github, gh-cli, vault, worktree, auth-outage, jengo-agi]
relevance_to_jengo: recurring blocker across every repo task of the org on the orchestration host; this is the fastest known diagnosis order
---

# Org GitHub CLI auth outage: diagnosis order

## Core Claim

On the orchestration host, the `gh` keyring account of the CI/org identity can be genuinely revoked (`gh api user` returns `401 Bad credentials`) while other working credentials exist elsewhere on the machine. Switching keyring accounts does nothing when the underlying token is dead. The useful skill is to tell the failure modes apart and try the credential sources in a sensible order.

## Two failure modes that look alike

- **Auth failure (401 Bad credentials):** the token itself is dead or revoked. `gh auth switch` to that account succeeds but every call still 401s.
- **Visibility failure (`Could not resolve to a Repository`):** the token is fine but the authenticated account is not a collaborator on that org's repos. This is easy to conflate with the first mode, so check both independently, and note in the task comment which credentials were tried and what each returned.

A shell-profile `GH_TOKEN` environment variable overrides the keyring, so it must be unset in the same call as `gh auth switch` (shell state does not persist between tool calls in some shells).

## Credential sources, in the order to try them

1. **A vault-stored token for the org identity.** Once the vault entry has been rotated to a classic personal access token with an expiry date, it is the most reliable source: it does not depend on any checkout still existing and does not silently die the way ephemeral CLI grants do. Retrieve it into an environment variable for the single command, never print it, never write it to a file.
2. **A token embedded in the `origin` remote URL of an existing local clone or task-named worktree** (`git remote get-url origin`). Older checkouts sometimes carry their own independently issued token. These ephemeral grants can go dead without notice, so treat any previously seen one as probably dead. For a review dispatch, look first for a worktree named after the exact task id: it is likely already on the right branch.
3. **SSH remote aliases** keep `git fetch/push` working independently of `gh`, but do not help `gh api` or `gh pr` calls.
4. If everything dead-ends, route to a human (`needs input`) with the list of what was tried, and flag the dead credential for rotation.

## Rules

- Use a found token inline (`GH_TOKEN="<token>" gh ...`) for the single command; never run `gh auth login` with it, never paste it into a ticket, note or knowledge file, and delete any temp file it was parked in. If a live token was found embedded in a remote URL, report it for rotation instead of copying it.
- Do not borrow another person's account token to work around a missing permission.
- When documenting an occurrence, record which sources were tried and their outcome class (401 versus not-a-collaborator), not the token values or prefixes.
- The same outage recurred across many repos of the org (core infra, task tracker, desktop client, components, a coaching platform, an accounting app, a meeting tool, and others); the fix generalises by repo, but check per repo which credential sources apply.

## Side facts recorded at the time

- A task-tracker repo deployed from `main`, not `develop`: a PR merged into `develop` never shipped, so PRs for that repo should target `main`.
- In PowerShell, clearing the token variable only lasts for that invocation; combine the unset and the `gh auth switch` in the same call.

## Connections

- [[seo-god-github-cli-tokens-revoked-pr-creation-blocked]] - the same class of outage for a different account, fixed via a vault credential.
- [[github-multi-account-workflow]] - general multi-account `gh` handling on this host.
- [[gh-pr-list-open-state-false-empty-crosscheck-worktree]] - a related but distinct failure: a visible repo returning a false-empty PR list under the wrong account.

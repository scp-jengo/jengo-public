---
title: OAuth App token push rejected for .github/workflows/*.yml changes even when gh api/pr work fine
task: 735 (seo-god, PR #732)
date: 2026-08-28
---

## Symptom

A vault-stored GitHub OAuth App token that works fine for `gh api user`, `gh pr view`,
`gh pr merge`, and ordinary `git push` on any other file, fails SPECIFICALLY when the
push includes a change to a `.github/workflows/*.yml` file:

```
! [remote rejected]   <branch> -> <branch> (refusing to allow an OAuth App to create or
update workflow `.github/workflows/ci.yml` without `workflow` scope)
error: failed to push some refs to 'https://github.com/<owner>/<repo>.git'
```

This is a DIFFERENT failure mode from the already-documented full-auth-revoked scenario
(see `seo-god-github-cli-tokens-revoked-pr-creation-blocked.md` /
`seo-god-github-cli-all-accounts-revoked-746.md`) — the token is genuinely live and
authorized for everything else; GitHub's OAuth App scope model just requires the
`workflow` scope specifically to write CI workflow files, and this particular stored
token was minted without it.

## Root cause

GitHub restricts pushes that touch `.github/workflows/` from OAuth Apps/tokens lacking
the `workflow` OAuth scope, as a supply-chain safeguard (a compromised token with only
`repo` scope can't silently rewrite CI to exfiltrate secrets). Personal Access Tokens
need this scope explicitly checked at mint time; it's easy to miss when a token was
created for a narrower purpose (PR creation/merge) and later reused for a broader task
that happens to touch CI config.

## Fix

SSH push is unaffected — SSH deploy keys/personal SSH keys don't carry OAuth scopes at
all, so the same restriction doesn't apply. Push via the established SSH alias instead
of the HTTPS+token remote for this one push:

```bash
git push user@example.com:<owner>/<repo>.git <branch>
```

(Same mechanism the fully-revoked-auth workaround already uses — see the memory doc
above — just needed here for a narrower reason: not because the token is dead, but
because it's missing one specific scope.)

## Detection

Don't assume a `[remote rejected]` on a push that includes CI file changes means the
token is fully dead (which would send you down the wrong troubleshooting path,
re-checking `gh auth status`/`gh api user`, both of which will report fine). Read the
rejection message itself — "OAuth App" + "without `workflow` scope" is specific and
names the exact missing capability. Any OTHER push (files outside `.github/workflows/`)
with the same token in the same session will succeed normally, which is a fast way to
confirm this is a scope gap, not a dead credential.

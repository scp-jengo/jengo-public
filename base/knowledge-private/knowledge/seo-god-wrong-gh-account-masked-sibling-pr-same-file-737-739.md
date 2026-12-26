---
title: Wrong-account gh pr search silently masked a sibling PR touching the same file
source: JengoWork task 737 (SEO God meta tags), overlapping with task 739 / PR #703
type: discovery
date_integrated: 2026-08-26
tags: [github-multi-account, duplicate-work, seo-god, step-0-protocol]
relevance_to_jengo: concrete failure of the GH-ACCOUNT PRE-CHECK step-0 protocol, caught only by accident via a shared knowledge-repo read, not by the protocol itself
---

# Wrong-account gh pr search silently masked a sibling PR touching the same file

## Core Claims

1. On SEO God (owner/seo-god), all three local `gh auth` accounts are broken for
   this repo: `owner` and `<ci-account>` have dead/revoked keyring tokens (401 Bad
   credentials on `gh api user`), and `a client-Insights` (delivered via a shell-profile
   `GH_TOKEN` env var, active by default) has zero collaborator access to the repo at all.
2. `gh pr list --repo owner/seo-god --state open --search "<keyword>"` under the
   `a client-Insights` account returned a clean, well-formed empty array `[]` for every
   search — no error, no warning — even though a real, open, unmerged PR (#703, task 739,
   branch `fix/739-seo-god-brand-disambiguation`) existed touching the exact same file
   (`frontend/index.html`) with directly overlapping content (meta description, canonical
   URL, OG tags).
3. The overlap was only discovered by accident: `git status --porcelain` in the shared
   `jengo-knowledge-private` clone (run as a routine pre-commit check for the mandatory
   final integration step) showed `logs/reflection.log.md` already had uncommitted
   modifications from an earlier session on this exact machine, and `git diff` on that
   file revealed a same-day reflection entry describing task 739's PR #703 shipping the
   identical class of tags to the identical file.
4. Without that accidental read, the task-737 session would have shipped (and did
   initially commit + push, before the correction) a full duplicate set of meta
   description/canonical/OG tags with different, weaker copy than #703's
   brand-disambiguation-focused version — guaranteed to produce a real merge conflict
   and a wasted/inferior competing implementation.

## Key Concepts

- **GH-ACCOUNT PRE-CHECK** (already-documented step-0 protocol): warns that `gh pr list
  --search` under the wrong account returns a silent empty `[]`, indistinguishable from a
  genuinely empty result, and instructs switching to the repo's correct account before
  trusting a search. This case shows the protocol's *detection* step (verify the account
  actually has access) is necessary but was skipped in practice — the search was run
  under the default active account without first confirming `gh api user` succeeded for
  it, and the empty result was taken at face value.
- **Reflection-log-as-accidental-oracle**: the shared `jengo-knowledge-private` repo's own
  `logs/reflection.log.md` — read as a matter of course before any commit to that shared
  file, per existing race-avoidance protocol — turned out to be a higher-signal duplicate-
  work detector than the GitHub-side search tooling itself, because every session that
  correctly completes the mandatory final integration step leaves same-day evidence of
  exactly what it shipped and where, regardless of whether gh CLI could see it.

## Implications for Jengo

- Before trusting an empty `gh pr list --search` result on ANY repo, actually run `gh api
  user` (or equivalent) under the active account FIRST and confirm it succeeds — don't
  infer account health from the search call not erroring, since a wrong-account search and
  a genuinely-empty search are byte-identical in output.
- On a repo already known to have broken/multi-account gh CLI issues (see companion memory
  `seo-god-github-cli-tokens-revoked-pr-creation-blocked`), treat EVERY `gh pr list`
  result as unverified until account health is confirmed — the existing memory already
  flags PR *creation* as blocked, but this incident shows PR *search* is silently
  unreliable too, which is a stronger and more dangerous failure mode (it doesn't error,
  it lies by omission).
- When gh CLI is known-broken for a repo, `git worktree list` in the base repo (structural
  cross-check, already in the step-0 protocol) is the one source immune to the account
  problem — it would have shown the `seo-god-739` worktree directly. That check should be
  weighted higher, not treated as a fallback, on any repo already flagged with gh CLI
  auth issues.
- A same-day scan of the shared knowledge repo's reflection log for the same repo/product
  name, before starting implementation, is cheap insurance against exactly this failure
  mode when gh-side detection is known-unreliable.

## Connections to Existing Knowledge

- [[seo-god-github-cli-tokens-revoked-pr-creation-blocked]] — the underlying broken-gh-CLI
  root cause this incident traces back to.
- [[seo-god-marketing-site-had-zero-seo-infra-739]] — the sibling task/PR whose content
  this task nearly duplicated.
- [[github-multi-account-workflow]] — general multi-account gh CLI discipline; this
  incident is a concrete confirmed occurrence of the exact silent-empty-list risk that
  doc already warns about, on a repo where account switching alone doesn't fully solve it
  since ALL accounts are broken for this specific repo.

## Actionable Takeaways

- Add an explicit `gh api user` health check as a required step, not just an account
  switch, before trusting any `gh pr list --search` empty result — especially on repos
  with a known gh-CLI-broken memory entry.
- When correcting an already-pushed duplicate commit mid-session (as happened here):
  revert to the clean base with `git checkout origin/<base> -- <path>`, re-implement only
  the genuine delta, push a new corrective commit (not a force-push amend), and post a
  plain-language correction comment on the task rather than silently overwriting the
  earlier claim.

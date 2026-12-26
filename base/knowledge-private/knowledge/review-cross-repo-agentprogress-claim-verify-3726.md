---
title: Reviewing a PR whose own narrative claims work in a DIFFERENT, unlinked repo
source: JengoWork task 3726 review session, 2026-09-22
type: pattern
date_integrated: 2026-09-22
tags: [review, cross-repo, jengomail, jengo-system-private, claim-verification, vault]
relevance_to_jengo: Jengo's ecosystem has many sibling repos (JengoMail, taskmanager, jengo-agi, jengo-system-private tooling, ...) and a single task frequently spans two of them — a feature repo plus jengo-system-private (scripts, vault entries) that consume it. A PR's own AGENT_PROGRESS.md/comment can claim a sibling-repo change landed with zero evidence inside the reviewed diff.
---

# Reviewing a PR whose own narrative claims work in a different, unlinked repo

## Core Claim
Task 3726 ("Use JengoMail API key instead of raw IMAP") had a Done-when item ("Jengo's vault
entry/tooling ... use the JengoMail key instead of raw IMAP") that PR #42's own AGENT_PROGRESS.md
entry and ClickUp comment both claimed was satisfied — "also rewrote
jengo-system-private/tools/imap-manage.js ... filed task 3906 ... vault entry". But `jengo-system-private` is a **separate repo from `<github-org>/jengomail`**, and
`imap-manage.js` did **not** appear anywhere in PR #42's own file list (`gh pr view --json files`).
A reviewer who only diffs the PR under review would have no way to confirm or deny that claim from
the PR itself — it is invisible to the reviewed diff by construction.

Verified independently and found **true**: `jengo-system-private`'s own git log showed a real,
already-pushed commit (`905e3ee`, same day) rewriting `imap-manage.js` to call the new API with an
env-var-sourced key instead of a hardcoded IMAP password (188 deletions, old password fully gone —
not just a fallback). The claimed vault placeholder (`vault-api.py credential <project> <id>`) also existed
exactly as described, including the correct activation instructions in its own notes field.

## Key Relations
- This is a narrower, more concrete instance of the review checklist's general "verify claims,
  don't inherit them" theme (DEFERRAL-TARGET CHECK, NO-PR/GROUND-TRUTH VERIFICATION,
  CROSS-TASK-CONVERGENT-PR-SUPERSET) — but none of those existing checks specifically cover "this
  PR's own narrative claims a change in a DIFFERENT repo with zero diff evidence in the PR under
  review". The claim isn't wrong scope inside the reviewed repo; it's a claim about a sibling repo
  that the reviewed diff structurally cannot confirm or refute.
- Related to `jengomail-scoped-api-key-read-search-send-3726-stale-technical-notes.md` (same task,
  refinement-time stale-premise finding) and `jengomail-api-key-refinement-taskmanager-precedent-3726.md`
  — this note covers the review-time verification step those earlier notes didn't need, since they
  were written before the implementation/PR existed.

## Implications for Jengo
- When a task's Done-when spans two repos (a feature repo + jengo-system-private tooling, or a
  feature repo + a vault entry), and the PR under review only lives in one of them, treat any
  cross-repo claim in the PR's own AGENT_PROGRESS.md/comment as unverified until checked against
  the OTHER repo directly: `git log --oneline -- <claimed-path>` in that repo's own local clone
  (or `gh api .../commits?path=...` if no local clone is handy), confirmed pushed to the tracked
  branch. Don't skip this just because the PR you're actually reviewing looks otherwise complete.
- Vault credential claims ("filed at project X, credential Y") are similarly cheap and worth a
  direct `vault-api.py credential <project> <id>` check rather than trusting the stated IDs — a
  wrong or stale ID here would leave the "no vault/password change needed" acceptance criterion
  silently unmet even though the code-side PR is perfect.
- This generalizes beyond JengoMail: any Jengo task whose scope legitimately spans a feature repo
  and `jengo-system-private`'s own scripts/vault should get this same two-repo check before
  approving.

## Actionable Takeaways
- Before approving a PR whose own narrative (AGENT_PROGRESS.md entry or ClickUp comment) claims a
  change in ANY repo other than the one you're diffing, `git log`/`gh api` that other repo for the
  claimed file and confirm the commit is real and pushed, not just claimed.
- Cross-check any cited vault project/credential ID directly via `vault-api.py credential <p> <c>`
  rather than trusting the ID as stated.

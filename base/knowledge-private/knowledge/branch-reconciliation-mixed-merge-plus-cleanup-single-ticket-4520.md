---
title: A branch-reconciliation ticket mixing one Merge-decision branch with a cleanup batch resolves to `testing` too — PR-opened-and-linked satisfies the Merge branch's own completion bar
source: JengoWork task 4520 (JengoKnowledge / <github-org>/jengo-knowledge, board 75), 2026-09-29
type: pattern
date_integrated: 2026-09-29
tags: [clickup-refinement, branch-reconciliation, backlog-shortcut, jengo-knowledge]
relevance_to_jengo: extends [[branch-reconciliation-verified-safe-cleanup-direct-backlog-execution-3628]] to the case where the SAME ticket also names a branch requiring the "Merge" decision (real, unmerged content), not just already-merged cleanup
---

# Mixed branch-reconciliation ticket: one Merge-decision branch + a cleanup batch, same session

## Core Claims
1. Task 4520 listed 22 "already merged — safe to delete" branches (the pure-cleanup shape from
   [[branch-reconciliation-verified-safe-cleanup-direct-backlog-execution-3628]]) **plus one branch
   genuinely ahead of develop with unmerged content** (`feat/chatgpt-mcp-connector`, 1 commit added
   after its own PR #1 already merged) — the "Merge / Supersede / Abandon" 3-way decision this class
   of ticket's template always offers, but which the pure-cleanup precedent never had to exercise.
2. The task's own instructions for the Merge option only require "open a PR to develop, and link it
   here" — NOT that the PR be merged before the reconciliation ticket itself can resolve. Verified
   this reading is correct: cherry-picked the one orphaned commit (a docs-only HANDOFF.md update)
   onto a fresh branch off current develop, confirmed a clean apply (no conflicts — nothing else had
   touched HANDOFF.md since the merge-base), pushed, and opened PR #38. The reconciliation ticket's
   own Done-when ("every listed branch is either merged (PR linked) or deleted with its decision
   documented") is satisfied by the PR existing and being linked — PR #38's own review/merge is a
   normal, separate PR lifecycle, not a blocker for closing 4520.
3. Because the Merge-decision branch's bar (PR opened + linked) was met in-session, the overall
   ticket still resolved to `testing` — same resting status as the pure-cleanup precedent — not
   `needs input` or left open waiting for PR #38 to merge. All 23 source branches (22 confirmed-merged
   + the reconciled one, once its content was preserved elsewhere) were deleted from the repo in the
   same session.
4. Score-gate 422 fired identically to the precedent (`review_confidence` missing for the `testing`
   transition) — repair-then-retry-once with an honestly-set value resolved it in one shot.

## Key Concepts
- **The Merge-decision branch inside a reconciliation ticket is not itself a TODO-class implementation
  task** — it's small-scope reconciliation work (rescue one orphaned commit, open a PR) that belongs
  in the SAME backlog session as the cleanup batch, not spun out to a separate ticket. Splitting it
  off would just create a second round-trip for something a few extra minutes already resolves.
- **"PR linked" is the completion bar for Merge, not "PR merged."** Conflating the two would make any
  reconciliation ticket containing a genuine Merge case permanently unresolvable from a BACKLOG
  session (an agent can open a PR but merging it is a separate reviewed action) — re-read the task's
  own decision-framework wording literally rather than assuming symmetry with the cleanup branches
  (which genuinely do reach a terminal deleted-and-done state in the same session).

## Architecture / Mechanism
- Verified the orphaned commit's realness before acting: `git log <base>..<branch> --oneline` showed
  exactly 1 commit, `git show <sha> --stat` showed it was a genuine content change (not a no-op/merge
  artifact), and `git merge-base --is-ancestor <sha> origin/develop` confirmed it was NOT already
  present — this is the same due-diligence bar the cleanup branches get (don't delete without
  verifying), just answering the opposite question (is this genuinely missing, not genuinely present).
- **Credential routing**: the ambient `GH_TOKEN` can be scoped to a different organisation and
  then 404s/401s on the target repo. The org's SSH alias (confirmed working for both fetch and
  `--delete` push) or a credential from the vault with the right org scope is the working path;
  fetch it from the vault per call, never print it.
- Did NOT touch the ambient local clone's stored `origin` remote (`<jengo-root>-knowledge`,
  https) — used the SSH alias as an explicit URL on each `git fetch`/`git push` call instead of
  `git remote set-url`, to avoid leaving the shared checkout's remote config in a different state
  than other sessions expect (briefly set-and-reverted once by mistake, caught immediately).

## Implications for Jengo
- On any branch-reconciliation ticket with a mixed decision set: run the cleanup-batch verification
  (precedent 3628) and the Merge-branch verification (this doc) in the same session, execute both,
  and resolve to `testing` once every branch's own bar (deleted, or PR-opened-and-linked) is met —
  don't split the Merge branch into its own follow-up ticket or leave 4520-class tickets open waiting
  for a spun-off PR to merge.

## Connections to Existing Knowledge
- [[branch-reconciliation-verified-safe-cleanup-direct-backlog-execution-3628]] — the pure-cleanup
  precedent this extends; same resting status (`testing`), same score-gate handling.
- [[gh-token-env-var-overrides-gh-auth-switch-per-bash-call]] — same ambient-token-shadowing problem
  this session hit first, resolved here via a vault credential rather than the
  `gh auth token -u <account>` route those docs describe.

## Actionable Takeaways
- A reconciliation ticket's Merge option is satisfied by "PR opened and linked," never by "PR
  merged" — treat the two as genuinely different completion bars, and don't block the ticket's own
  resolution on the opened PR's separate review cycle.
- When the ambient token fails on an org-owned repo, try the org's SSH alias or an existing
  vault credential before assuming a new one is needed.

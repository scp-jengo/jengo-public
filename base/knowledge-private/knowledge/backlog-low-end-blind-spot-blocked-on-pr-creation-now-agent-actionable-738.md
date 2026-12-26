---
title: BACKLOG low-end blind spot, sixth branch — thread says "blocked on PR creation", but that blocker is now agent-actionable (vault token), so finish it and rest at `review`
source: JengoWork task 738 (board 5, SEO God) — 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [orchestration, jengo-agi, live-status-guard, backlog, re-queue-bug, github-auth, vault, seo-god]
relevance_to_jengo: Extends backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md (3-way branch) and the intentional-rescope / own-session branches with a case where the "blocker" in the thread has since been dissolved by a discovery made elsewhere the same day (seo-god-github-cli-all-accounts-revoked-746.md, FIX FOUND section).
---

# Low-end blind spot, sixth branch: the thread's blocker is no longer a blocker

## Core claims

1. The low-end blind-spot protocol keys its resting status on what the LAST verification
   found (never verified → `feedback`, passed → `testing`, failed → `todo`). All three assume
   the thread's work is *merged* and the only question is whether it's live. Task 738 showed a
   fourth shape: the thread documents a finished, self-verified branch that was never merged
   because the session hit an external blocker ("gh CLI credentials dead, a human needs to open
   the PR"), and the task then collapsed to `backlog` via the re-queue bug — landing on a
   BACKLOG dispatch that would normally refine from scratch.
2. Before treating a thread's blocker as still binding, check whether it has been dissolved
   since the comment was written. Here the blocker (PR creation) was dissolved the same day by
   the FIX FOUND in `seo-god-github-cli-all-accounts-revoked-746.md`: vault entry (`[key removed]`, owner account) creates PRs fine. A comment saying "needs a
   human" is a snapshot of what that session could see, not a fact about the world.
3. When the blocker is dissolved and the remaining step is agent-safe and reversible (opening a
   PR is both), the right move is to FINISH that step rather than reconcile or refine: fresh
   worktree on the pushed branch → merge current `develop` → re-run the verification gate on the
   merged result (never trust the thread's numbers — develop had moved 14 commits) → push →
   `gh pr create` with the vault token → one consolidating comment → evidence file via the
   native `POST /api/items/{id}/attachments` route → `PUT status=review`. Resting status is
   `review`, not `feedback`/`testing` (nothing is merged) and not `refined` (nothing is left to
   spec) and not `needs input` (nothing is left for a human except the review itself).
4. Refinement would have been actively harmful: the description is the original ticket text
   and rewriting it into a Definition of Ready would have queued a second implementation of
   work that already exists on a pushed branch (pitfall #8, plus a guaranteed duplicate PR).

## Concrete evidence (task 738)

- Live GET: `backlog`, orderindex 0 < refined's 2 → literal guard says proceed.
- Thread: 2 comments, both from Jengo, describing FAQPage JSON-LD + static About/FAQ fallback
  + React sections, "build clean, 134/134", "blocked on PR creation", branch URL.
- `git ls-remote` confirmed the branch; `gh pr list --head` (with the vault token — the default
  `<ambient-account>` GH_TOKEN can't even see the repo) confirmed no PR existed; sibling PR #703
  (task 739) already merged.
- Merge of current develop: only `AGENT_PROGRESS.md` conflicted (append-only agent log, keep both
  sides). Gate on merged result: `npm run build` clean, `vitest run` 142/142 (was 134 at the time
  of the thread — develop had added tests). JSON-LD re-validated: 2 blocks, FAQPage with 7
  questions.
- PR #728 opened, MERGEABLE (mergeStateStatus UNSTABLE = the known Actions billing block, not a
  real failure). Comment id 2711, attachment id 146, `PUT status=review` → no `err`.

## How to apply

On any BACKLOG dispatch where the thread names a *pushed branch* plus a blocker phrased as
"needs a human to open the PR" / "gh auth dead":
1. Check the matching vault project for a GitHub credential (cred works for any
   `owner`-owned repo; <github-org> org repos are still blocked — see
   `seo-god-github-cli-tokens-revoked` memory).
2. If a token works: finish the PR step as above and rest at `review`. If not: post one comment
   confirming the branch is still current, and rest at `needs input` (the thread's own status).
3. Never re-refine. Never re-implement.

Same shape is very likely waiting on seo-god tasks 298, 338, 260, 350, 771 (all "no PR, needs
input" in `worktrees.pool.md` for the same reason) — those are TODO/needs-input dispatches, not
BACKLOG, but the fix is identical.

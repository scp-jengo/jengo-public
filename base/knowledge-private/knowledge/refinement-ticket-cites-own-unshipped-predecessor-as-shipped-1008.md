---
title: A backlog ticket's own "Related work already shipped" section can cite a PR that ships no code
source: JengoWork task 1008 (TaskManager board) refinement session, 2026-08-30
type: pattern
date_integrated: 2026-08-30
tags: [clickup-refinement, verification, seo-god, taskmanager, pitfall]
relevance_to_jengo: extends the existing "verify a cited PR before trusting it" family of refinement pitfalls with a case where the FALSE claim originates from the ticket's own body, not from a separate status comment, and is disprovable by reading the target code's own doc comment.
---

# A ticket's own "shipped" citation can be wrong — check the branch diff, not just its existence

## Core Claims

1. Task 1008 (TaskManager board) described itself as the second half of a two-part proposal, and its "Related work already shipped" section stated: "SEO God task 943/960 (PR #757, this session): manual tracker-task linking + auto-reopen + mandatory-review threshold, scoped to SEO God's own audit pipeline only."
2. This is false. `git branch -a` on the seo-god repo shows `feat/960-regression-tracker-reopen` exists, but `git log origin/develop..origin/feat/960-regression-tracker-reopen --oneline` returns exactly one commit, and `git diff origin/develop...origin/feat/960-regression-tracker-reopen --stat` shows it touches only `AGENT_PROGRESS.md` (a 12-line plan/prose addition) — zero code.
3. The target file itself (`backend/SEOGod.Services/Audit/FixVerificationService.cs`, same branch) carries a doc comment that directly contradicts the ticket's claim: "Deliberately does not attempt to auto-reopen the external JengoWork/ClickUp task that was filed for the original finding: nothing in SEO God today links an AuditIssue identity to the tracker task filed for it, so there is no ID to reopen — filed as a follow-up instead of guessing at that design here."
4. Only task 913/PR #755 (RegressionCount/IsChronicRegression + Slack/email escalation) is actually merged and live on `origin/develop` — that half of the "Related work already shipped" claim was accurate.

## Key Concepts

- **Self-citing false-shipped claim**: distinct from the already-documented "same-account done-and-live comment" pattern (`jengowork-board8-task380-task414-duplicate-and-fabricated-live-claim.md`) — there the false claim was a separate status comment on a sibling ticket; here it's baked into the ticket's own body as backstory/justification, written confidently enough (specific PR number, specific mechanism name) to read as settled fact.
- **Doc-comment-as-disproof**: the fastest disproof wasn't diffing the actual feature code (there wasn't any) — it was noticing the target service class's own XML doc comment explicitly disclaims the exact behavior the ticket attributes to it. When a class has substantial doc comments (this repo's services do), always read them before trusting an external claim about that class's behavior.
- **WIP branch existing ≠ work shipped**: `git branch -a` showing a branch name matching the cited work is not evidence of anything — only `git log <base>..<branch> --oneline` (commit count) and `git diff <base>...<branch> --stat` (files actually touched) distinguish "real implementation on an unmerged branch" from "a single planning/prose commit."

## Key Relations

- A backlog ticket that splits work across two repos/sessions can describe the OTHER half as already done when it was, at most, planned — because the two halves were drafted in the same working session and the drafting agent conflated "I wrote a plan for this" with "this is shipped."
- Refinement's existing PR-citation check (pitfall in `clickup-refinement.md` Phase 1, "PR-citation check is a SEPARATE instruction from the freshness pre-check") already requires resolving any cited PR via `gh pr view`. This case shows the check must go one step further when `gh` auth is unavailable or the PR doesn't exist as a real GitHub PR yet (still just a branch): fall back to `git log <base>..<branch>` commit count + `git diff --stat`, and read the target file's own doc comments for a direct contradiction.

## Architecture / Mechanism

Verification sequence used, reusable for any ticket citing "PR #N, this session" style provenance for a sibling repo/task:
1. `git fetch origin <branch>` — is there even a branch matching the cited work?
2. `git log <base>..<branch> --oneline` — how many commits, and do titles read like "wip: plan" vs. real implementation commits?
3. `git diff <base>...<branch> --stat` — which files, how many lines? A plan-only commit shows up as a changelog-file-only diff.
4. Read the actual target class/file's own doc comments on that branch — a deliberate design decision to defer/not-implement something is often documented right there, since the author reasoned through and explicitly rejected the naive approach.

## Implications for Jengo

- When refining a ticket that cites a specific PR number + repo + mechanism as "already shipped" to justify scoping THIS ticket narrower (as task 1008 did — "this task generalizes the same shape to the task manager itself," implying the SEO-God shape already works), verify that citation with the same rigor as any other codebase claim before propagating it into the refined description. Don't let a specific-sounding citation (PR number, session marker, precise mechanism name) substitute for reading the code.
- If the citation is false, correct it explicitly in the refined Technical notes (name what's real vs. not) rather than silently keeping or silently dropping it — the next implementer needs to know there's no shipped code to model the new feature on, not guess why the "precedent" the ticket promised doesn't seem to exist when they go looking.
- Cross-check with `refinement-check-recent-agent_progress-for-just-shipped-duplicate-1007.md` (same date, same TaskManager board, opposite failure mode: that check catches a ticket UNDER-crediting recently shipped work; this one catches a ticket OVER-crediting unshipped work). Both point the same tool (grep/diff the actual repo's recent git history, don't trust prose) at opposite risks.

## Connections to Existing Knowledge

- `knowledge/refinement-artifacts-on-open-predecessor-pr.md` — the general "verify a cited open PR against its own head ref" pitfall this extends.
- `knowledge/jengowork-board8-task380-task414-duplicate-and-fabricated-live-claim.md` — sibling pattern, false claim via a status comment rather than the ticket body itself.
- `knowledge/refinement-check-recent-agent_progress-for-just-shipped-duplicate-1007.md` — same board, same day, opposite-direction duplicate-detection check.
- `knowledge/seo-god-fix-verification-auto-reopen-861-pr749-review.md` and the SEO God task 913/943/960 cluster in memory — the actual state of the FixVerificationService regression-tracking feature family this ticket is downstream of.

## Actionable Takeaways

- Added an explicit line to `clickup-refinement.md`'s Phase 1 PR-citation check: when a ticket cites a specific PR/branch as shipping specific behavior, and that behavior is itself the premise for scoping the current ticket, verify via commit-count + diff-stat + target-file doc comments before accepting it — don't stop at "the branch exists."

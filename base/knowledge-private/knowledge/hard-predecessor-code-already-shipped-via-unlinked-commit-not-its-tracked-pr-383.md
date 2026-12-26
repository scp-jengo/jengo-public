---
title: Hard predecessor's code already shipped on main via an unlinked commit — its own tracked PR and ClickUp status both still said "not done"
source: JengoWork task 383 (coachingplatform / Coach OS, board 8)
type: pattern
date_integrated: 2026-08-31
tags: [clickup, jengowork, dependency-chain, hard-predecessor, coachingplatform, git-verification]
relevance_to_jengo: the UPSTREAM-DEPENDENCY / HARD PREDECESSOR check must verify code presence directly, not infer it from the predecessor task's ClickUp status or its cited PR's GitHub state — both can be stale in a repo that ships work through unlinked commits
---

# Hard predecessor shipped via an unlinked commit, not its own tracked PR

## Core Claims

1. Task 383's Done-when list had a HARD PREDECESSOR line: "task 414 (EmailService) merged to main — currently only exists on open PR #9." Both signals a shallow check would trust said "not done": task 414's live ClickUp status was still `feedback` (not `testing`/`done`), and PR #9 was still `OPEN` on GitHub.
2. Neither signal was true. `git show origin/main:backend/Coach.Api/Services/EmailService.cs` proved the full, real implementation (matching task 414's own review comments line-for-line, including a CHANGES REQUESTED fix that had been applied) was already on `main`.
3. It got there through a commit (`ded3716`) whose message ("feat(548): practical assessment + code editor + three-grade certificate") has **zero textual relationship** to task 414, EmailService, or PR #9 — this repo's convention squash-merges a large "shared sprint bundle" PR's *scope* into main incrementally under unrelated commit titles, while the bundle PR itself (#9) stays open indefinitely, still carrying ~15 *other* unrelated tasks.
4. PR #9's own GitHub state is therefore not informative for any single task bundled into it — it will look "not merged" forever, long after most of its individual pieces have already landed through other commits.

## Key Concepts

- **Unlinked-commit shipping**: a task's code lands on the target branch through a commit that has no textual reference (task ID, PR number, task title) to the task at all — grepping commit messages or PR search by ID/topic keyword (the standard Step 0 sources 1–5g) cannot find it.
- **Perpetual bundle PR**: a long-lived PR meant to carry an entire sprint's worth of tasks, whose own OPEN/MERGED state stops being a reliable signal for any one task inside it once the repo's actual shipping mechanism diverges from that PR (here: individual pieces get merged separately/differently while the bundle PR itself is never actually merged as a whole).

## Architecture / Mechanism

Sources checked, in order, before the actual fix was found:
1. ClickUp status of the predecessor task (414) → `feedback`. Looked unresolved.
2. `gh pr view 9 --json state,mergedAt` → `OPEN`, `mergedAt: null`. Looked unresolved.
3. `git show origin/main:backend/Coach.Api/Services/EmailService.cs` → full, real, already-reviewed implementation present, plus the wachtwoord-reset flow and welkomstmail wiring the same task described. Confirmed via `git grep`/`git log --oneline -- <path>` on the exact files task 414's description named.

Only step 3 was authoritative. Steps 1 and 2 were both misleading in the same direction (both said "not done"), which made the false signal feel doubly confirmed rather than raising suspicion.

## Implications for Jengo

When a task's Done-when list names a HARD PREDECESSOR via "task X (feature) merged to main/develop — currently only exists on PR #N":
1. Treat the predecessor's ClickUp status and its cited PR's live GitHub state as **hints, not proof**, in either direction — they can both say "not done" while the code already shipped, and (per the existing `hard-predecessor-at-review-not-merged-ship-behind-stub-interface.md` sibling doc) can also say "at review" while code is genuinely absent.
2. The only authoritative check is direct: read the actual file(s)/symbol(s) the predecessor description names, on the actual target base branch (`git show origin/<base>:<path>`, or `git grep`/`git log --oneline -- <path>`). If the described functionality is fully present, the predecessor is satisfied regardless of what its own tracking status says.
3. This is the mirror image of the "PR-ALREADY-MERGED SHORT-CIRCUIT" (which verifies a MERGED PR's diff actually delivered the acceptance criteria) pushed one level further upstream: don't even wait to find a merged PR — go straight to checking the code, since in a bundle-PR repo the merge event you'd be waiting for may never occur as a single traceable event at all.
4. Specific to coachingplatform (and any repo with a similarly long-lived "shared bundle" PR convention): do not treat that bundle PR's OPEN state as informative for any individual task bundled into it. Check the files directly every time.

## Connections to Existing Knowledge

- `hard-predecessor-at-review-not-merged-ship-behind-stub-interface.md` — same family, opposite direction (status says further along than the code actually is).
- `prose-declared-predecessor-implemented-but-never-marked-review-1006.md` — same repo (coachingplatform), a different variant of the same root problem (status/comment fields not reflecting real implementation state) caused by a different mechanism (progress notes written to the wrong field vs. code shipped through an unlinked commit).
- `re-filed-task-predecessor-not-actually-closed-stale-complete-pr-980.md` — general family: predecessor tracking state lags real repo state.
- Also useful for live verification once unblocked: a disposable SMTP test account from `https://api.nodemailer.com/user` (Ethereal, no signup) gives a real STARTTLS-capable SMTP host+credentials in one API call — genuinely proves an SMTP send path end-to-end (STARTTLS, AUTH LOGIN, DATA all accepted by a real server) without needing production credentials or a mocked transport. Used this session to verify task 383's per-tenant SMTP save→test→send flow live, including confirming the real password-reset flow routed through the tenant's own configured SMTP instead of the (unset in dev) global fallback.

## Actionable Takeaways

- For any HARD PREDECESSOR check, always verify by reading the actual code on the target branch before trusting the predecessor task's status field or its cited PR's GitHub state — do this even when both signals agree with each other, since a shared bundle-PR convention can make both wrong in the same direction.
- When verifying an email-sending feature headlessly, request a disposable Ethereal SMTP account (`curl -X POST https://api.nodemailer.com/user -d '{"requestor":"...","version":"1.0"}'`) instead of settling for build-clean-only or mocking the transport — it is a real external SMTP+STARTTLS server, free, instant, and needs no account.

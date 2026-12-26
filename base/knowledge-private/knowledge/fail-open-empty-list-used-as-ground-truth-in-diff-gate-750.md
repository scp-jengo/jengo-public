---
title: A monitor method's "fail open to empty list" convention becomes a false positive/negative when a NEW gate diffs its count
source: task 750 / PR #135 review (jengo-agi, status-change comment gate)
type: discovery
date_integrated: 2026-09-01
tags: [jengo-agi, fail-open, code-review, orchestration-service, reliability]
relevance_to_jengo: jengo-agi's own review protocol (AgentCoordinator.cs BuildReviewTaskPrompt) already
  documents dozens of "CHECK" patterns for exactly this shape of bug in the repos jengo-agi reviews —
  this is the first confirmed instance of the same bug class inside jengo-agi's OWN codebase, caught
  during a routine review of a new self-monitoring gate.
---

# Fail-open-to-empty-list convention becomes a false positive/negative when a new gate diffs its count

## Core Claims

1. `ClickUpMonitor.GetTaskCommentTextsAsync`/`JengoWorkMonitor.GetTaskCommentTextsAsync` fail open
   to an **empty list** (`[]`) on any exception (network blip, rate limit, deserialization
   failure) — this is a long-standing, pre-existing convention, reused unmodified by PR #135.
2. A sibling gate in the exact same file, `HasAttachmentAsync`, fails open the OPPOSITE direction —
   it returns `true` ("assume evidence present") specifically so a fetch failure can never cause a
   false revert. The class's own doc comment makes the reasoning explicit.
3. PR #135's new comment gate (`EnforceCommentGateAsync` + its `OnWorkPickedUp` snapshot) uses
   `GetTaskCommentTextsAsync`'s return value directly in arithmetic (`comments.Count > countAtPickup`)
   with no way to tell "genuinely fetched, count is low" apart from "fetch failed, defaulted to []".
4. This produces two independent failure directions from the SAME root cause, both real:
   - **False positive:** a fetch failure at session-end reads as "0 comments" → the gate can fire a
     spurious `[COMMENT GATE]` fallback comment even when a real explanation comment WAS posted.
   - **False negative (the more serious one):** a fetch failure at pickup silently records
     `countAtPickup = 0` for a task that already had real prior comments; if the post-session fetch
     later succeeds and returns that same nonzero count, `count > 0` reads as "a comment landed" even
     though the session added nothing new — the gate silently fails to fire on a genuine silent move,
     reproducing the exact "task 476" failure mode PR #135 exists to prevent.

## Key Concepts

**Asymmetric fail-open direction.** A fail-open value is only safe when its meaning matches what
"no action needed" looks like for every caller that will ever consume it. `GetTaskCommentTextsAsync`
returning `[]` on failure is safe for its ORIGINAL callers (e.g. `TryReconcileMergedReviewAsync`
scanning for a PR URL — an empty list there just means "no PR URL found, dispatch normally", which
is what a genuine empty comment history would also produce). It is NOT safe for a NEW caller that
treats the count as ground truth in a diff, because a diff-based check has no "harmless" empty case —
zero is a specific, meaningful value (no new comment) that a fetch failure and a genuine empty history
are now indistinguishable from.

## Key Relations

- A shared helper's fail-open convention is a contract with its EXISTING callers, not a general
  guarantee — a new caller must re-derive whether that same convention is safe for its own use, not
  inherit it.
- `HasAttachmentAsync` in the same file already solved this exact problem for the sibling [EVIDENCE
  GATE] by choosing the fail-open direction that matches "skip this round," not "assume the negative
  condition held." That precedent was available a few dozen lines away and was not consulted.

## Architecture / Mechanism

OrchestrationService.cs:514-517 (`OnWorkPickedUp`) and OrchestrationService.cs:1085-1088
(`EnforceCommentGateAsync`) both call `GetTaskCommentTextsAsync` and use `.Count` directly. Neither
call site can distinguish a real empty result from a swallowed exception, because the method's
signature (`Task<List<string>>`, non-nullable) throws away that distinction before the caller ever
sees it.

## Implications for Jengo

- When reviewing (or writing) any NEW code that diffs/compares a value returned by an EXISTING
  fail-open helper, check the helper's fail-open VALUE and ask: does this value collide with a
  legitimate real value the new code needs to distinguish? If yes, the helper needs a
  distinguishable-failure variant (return `null`, an `Ok`/`Result` wrapper, or an out-parameter) —
  don't assume "it already fails open somewhere else in this file" means the direction is safe for
  a new caller too.
- This applies with full force to jengo-agi's own codebase, not just the client repos it reviews —
  the review protocol's giant "CHECK" list (`AgentCoordinator.cs`, `BuildReviewTaskPrompt`) was
  written entirely from client-repo incidents; this is the first confirmed instance turned inward.

## Connections to Existing Knowledge

- Mirrors the existing `RATE-LIMIT-SWALLOWED-AS-EMPTY CHECK` pattern already baked into every review
  dispatch (a `.get("comments", [])`-style default reading a failed API call as "zero comments") —
  same shape, but inside jengo-agi's own C# service layer instead of a review agent's own Python-ish
  logic.
- Direct sibling of `EnforceMachineEvidenceGateAsync`'s `HasAttachmentAsync` fail-open-to-`true`
  convention (ClickUpMonitor.cs:571-585) and its documented `AttachmentUploadResult.TransientError`
  branch (OrchestrationService.cs:999-1006) — both exist specifically to keep a transient failure from
  masquerading as "evidence genuinely absent."

## Actionable Takeaways

- Added a new numbered CHECK ("sixty-eighth branch") to `AgentCoordinator.cs`'s `BuildReviewTaskPrompt`
  documenting this pattern for future review sessions on ANY repo, not just jengo-agi.
- Task 750 / PR #135 sent back to `todo` with this exact finding (file:line cited) rather than merged
  as-is — the core `IsCommentGateRequired` logic, test coverage, and ClickUp/JengoWork parity were all
  otherwise solid and independently re-verified (build clean, 37/37 tests).

## Update 2026-09-01 (round 2, review session) — fix verified correct, PR merged

The implementer's fix (commit 71bb6b6) changed both `GetTaskCommentTextsAsync` methods to return
`List<string>?`, returning `null` on any exception AND when the deserialized response itself is
`null` — all three `OrchestrationService.cs` call sites (`OnWorkPickedUp`'s snapshot,
`EnforceCommentGateAsync`'s diff, `TryReconcileMergedReviewAsync`'s PR-URL scan) now check for
`null` and fail open (skip the snapshot / skip firing the gate / dispatch normally) instead of
treating a failed fetch as zero. One minor imprecision that doesn't change the outcome: the new
code checks `if (response == null) return null;` rather than the old `if (response?.Comments ==
null) return null;` — a response body with a present-but-null `Comments` field (e.g. the
`{"err":"Rate limit reached"}` shape the RATE-LIMIT-SWALLOWED-AS-EMPTY check warns about) now falls
through to `response.Comments.OrderBy(...)`, throws a `NullReferenceException`, and gets caught by
the same outer `catch` block — still returns `null`, just via the exception path instead of an
explicit early return. Not worth blocking on.

Independently re-verified (fresh worktree already matching PR head, not just trusting the
implementer's claim): `dotnet build` clean, 37/37 tests pass, scope stayed tight (4 commits ahead
of develop, 0 behind, 5 files touched, all on-task). Merged PR #135 (squash, commit `d933c919`),
task moved to `testing`. The `AgentCoordinator.cs` CHECK this finding produced (see Actionable
Takeaways above) is now itself part of the review protocol that caught nothing further wrong on
the round-2 diff — a real instance of the harness's own review-checklist growth paying for itself
one round later.

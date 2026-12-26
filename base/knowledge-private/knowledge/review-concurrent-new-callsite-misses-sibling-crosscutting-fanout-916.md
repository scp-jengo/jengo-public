---
title: Concurrent new call site misses a sibling PR's cross-cutting fan-out — git can't flag it, only tracing every call site catches it
source: JengoWork task 916 (coachingplatform, PR #23, SSE streaming chat) review session
type: pattern
date_integrated: 2026-08-30
tags: [merge-conflict, code-review, cross-cutting-concern, git-auto-merge-blind-spot, coachingplatform]
relevance_to_jengo: seventieth-plus branch of the STACKED-PR/merge-conflict review checklist family in the task-916-style review prompt; a distinct failure shape from the existing REFACTOR-VS-CONCURRENT-FEATURE-ADDITION and STOWAWAY-SEMANTIC-DUPLICATE checks
---

# Concurrent new call site misses a sibling PR's cross-cutting fan-out

## Core Claim

When two sibling PRs are developed concurrently against the same base and one of them
(PR A) fans a cross-cutting behavior out across every EXISTING call site of a shared
method family (e.g. "inject X into the system prompt of every LLM call"), while the
other (PR B) ADDS A BRAND NEW call site to that same method family in the same window,
merging PR A into PR B produces a **zero-conflict, clean auto-merge** that nonetheless
silently omits the fan-out from PR B's new call site — because at PR B's own base
commit, that call site didn't exist yet, so PR A's diff has no line to conflict with.
Git's conflict detection is purely line-based; a structural obligation ("every call site
of this method needs this line") is invisible to it. Only re-tracing the actual current
call graph after the merge — not just resolving whatever conflict markers appeared —
catches the gap.

## Key Concepts

- **Textual auto-merge vs. structural completeness.** A clean `git merge` with zero
  conflict markers proves the two diffs don't touch the same lines. It proves nothing
  about whether the RESULT is internally consistent as a system (every sibling
  implementing the same interface, every entry point applying the same cross-cutting
  rule, etc).
- **The "brand new code, nothing to conflict with" blind spot.** This is distinct from
  the STOWAWAY-SEMANTIC-DUPLICATE pattern (two PRs independently define the SAME thing
  in non-overlapping locations, both survive) and from REFACTOR-VS-CONCURRENT-FEATURE-
  ADDITION (a refactor discards a concurrent small feature hiding inside a larger block
  it rewrites). Here, nothing is duplicated and nothing is discarded — a genuinely NEW
  piece of code (added by the PR under review) simply never received a rule that a
  SIBLING PR was busy fanning out across the codebase's OTHER, older instances of the
  same pattern at the same time.

## Concrete Example (task 916 / PR #23, coachingplatform)

PR #23 (task 916, SSE streaming chat) added `LlmService.DeelnemerChatStream` — a new,
6th entry point into the participant chat flow, sibling to the existing
`DeelnemerChat` (non-streaming) plus `Vraag`/`CoachChat`/`PlanCoachChat`/
`PlanStapCoachChat`. It also extracted `GesprekService.VoegToe`'s inline context-prep
logic (system prompt, tool-calling closure, historie) into a new shared
`BereidDeelnemerContextVoor` helper, reused by both the old non-streaming path and the
new streaming path.

While PR #23 sat open, sibling task 920 (PR #24, "tijdsbesef" — time-awareness) merged
to `main` first. It added `systeem = Tijdshulp.MetContext(systeem);` to all 5
PRE-EXISTING chat entry points (including the non-streaming `DeelnemerChat`), added a
`get_current_time` tool + tool-result case, and rewrote `GesprekService.Nu()` plus the
`historie` builder to carry `Tijdshulp.VerzendtijdPrefix`.

Merging `main` into PR #23's branch produced:
- A REAL conflict in `GesprekService.cs` (both PRs touched the exact block PR #23 had
  extracted) — resolved by hand, folding 920's `Tijdshulp` additions into the newly
  extracted `BereidDeelnemerContextVoor`.
- A CLEAN, zero-conflict auto-merge in `LlmService.cs` — because `DeelnemerChatStream`
  didn't exist at PR #24's base commit, PR #24's diff had nothing to conflict with there.
  The clean merge left `DeelnemerChatStream` as the ONLY chat entry point in the file
  without the `Tijdshulp.MetContext()` call — confirmed by `grep -n
  "Tijdshulp.MetContext" LlmService.cs` returning exactly 5 hits, all inside the
  PRE-EXISTING methods, none inside the new streaming method.

Live-verified after fixing: asking "welke dag en tijd is het nu" over the merged
streaming endpoint correctly triggered the model's `get_current_time` tool call (a
`status` SSE event reading "Ik kijk hoe laat het is…") and returned the correct live
Amsterdam date/time — proving the fix, not just the absence of a build error, since a
missing `Tijdshulp.MetContext()` call would still compile and stream fine, just silently
answer time questions wrong or refuse them.

## Detection Method

Whenever a merge/rebase resolves a REAL conflict inside a method-family that has a
established "every entry point does X" convention (grep for the shared line/call —
here `Tijdshulp.MetContext(` — across the whole file BEFORE the merge to establish the
count), re-run that same grep AFTER the merge and diff the counts against what you'd
expect (old count + 1 per new entry point the PR under review itself added). A count
that's short by exactly the number of new entry points the reviewed PR introduced is the
signature of this bug. Do this check specifically when:
1. The reviewed PR adds a NEW sibling to an existing family of near-identical methods
   (multiple LLM call wrappers, multiple webhook handlers, multiple CRUD endpoints for
   parallel entities), AND
2. The merge conflict report shows a conflict in an OLDER file in that same family but a
   CLEAN auto-merge in a file containing the new sibling method.

## Connections to Existing Knowledge

- Distinct from, but same review-family as,
  `review-new-code-reintroduces-adjacent-documented-antipattern.md` (REFACTOR-VS-
  CONCURRENT-FEATURE-ADDITION) and the STOWAWAY-SEMANTIC-DUPLICATE check embedded in the
  jengowork/clickup review prompt's Step 3 merge-resolution section.
- Same root mechanism as `stacked-pr-on-merged-predecessor-stale-diff-plus-concurrent-
  merge-gap-657.md` and `stm-get-base-permalink-stale-remove-filter-priority-after-
  sibling-merge.md`: a clean, marker-free auto-merge is never sufficient evidence of
  correctness when the two PRs share an implicit cross-cutting contract that git cannot
  see.

## Actionable Takeaway

Add this as an explicit sub-check under the existing merge-conflict-resolution review
protocol: **after resolving a conflict, if the reviewed PR added a new sibling to an
established method family, grep for that family's cross-cutting convention (auth check,
timeout wrapper, prompt-injection call, logging call, etc.) across the WHOLE file — not
just the lines that showed conflict markers — and confirm the new sibling has it too.**
A clean auto-merge is not evidence of completeness here; it's the absence of evidence,
because the two diffs never even discussed the same lines.

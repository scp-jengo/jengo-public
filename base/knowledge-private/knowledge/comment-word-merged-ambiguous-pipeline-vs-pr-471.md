---
title: An implementer comment's "merged" can refer to a deployed artifact, not the PR under review
source: task 471 (jengo-live-meeting), 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [review-protocol, pr-state-verification, clickup-comment-parsing]
relevance_to_jengo: prevents a reviewing session from skipping the mandatory gh pr view merge-state check on the strength of an implementer's own wording
---

# "Merged" in an implementer's ClickUp comment can mean a different thing merged, not this PR

## Core Claims
1. An implementer's "ready for review" comment can use the word "merged" to describe an
   already-merged UPSTREAM artifact (another PR's pipeline being deployed) rather than the
   CURRENT PR being reviewed getting merged to GitHub.
2. Read quickly, "PR #9 opened and merged pipeline deployed live" parses as "PR #9 was opened,
   then merged" — the actual intended parse is "PR #9 [was] opened, and [the already-]merged
   pipeline [from task 405/PR #2] [was] deployed live." The sentence is grammatically ambiguous
   without the surrounding context of what "the merged pipeline" refers to (a distinct task/PR
   named earlier in the same comment thread).
3. Task 471's own comment thread names task 405/PR #2 (a DIFFERENT PR, already merged to
   `master` weeks earlier) as "the merged pipeline" throughout — the implementer's later
   "opened and merged pipeline deployed live" comment reuses that exact phrase for the deploy
   action, not to claim PR #9 itself was merged.

## Key Relations
- A ClickUp/JengoWork comment's prose is not authoritative for PR merge state — `gh pr view
  --json state,mergedAt` always is, per the existing review protocol's STEP 2.
- This ambiguity is dangerous specifically because it could trigger a false-positive on the
  DUPLICATE-INVOCATION SHORT-CIRCUIT or an "already-shipped, no action" exit — both of which
  fire on the belief that nothing is left to review.

## Implications for Jengo
Confirmed on task 471: `gh pr view 9` showed `state: OPEN, mergedAt: null` despite the
comment's own "PR #9 opened and merged pipeline deployed live" wording. Following the existing
protocol (always verify merge state via `gh pr view`, never trust comment text) caught this
correctly — no protocol change needed, but the specific ambiguous phrasing is worth naming so a
future reviewing session recognizes it immediately rather than re-deriving the parse from
scratch, especially under time/token pressure where a comment's surface wording might be used as
a shortcut past the mandatory live check.

## Connections to Existing Knowledge
Sibling to the existing "MIGRATED-TASK COMMENT ORDER CHECK" and "generalized verdict never
actuated" checks already in the review protocol — all three are instances of "comment prose is a
claim to verify against live state, not a fact to inherit."

## Actionable Takeaways
When a review-flow comment says "opened and merged" (or similar) about a PR, always resolve
merge state via `gh pr view` before deciding whether review work remains — even when the
comment's own wording reads as if it already answers the question.

---
name: decision-needed-someday-no-comment-genuine-needs-input-3490
description: A "DECISION NEEDED" ticket asking whether to un-stick a someday-parked task is genuine needs-input, not a resolve-it-yourself case, when no comment explains the someday move and the ask is a priority call rather than a fact check
metadata:
  type: pattern
---

Task 3490 asked whether to re-prioritize #3265 (a fully-refined, small, machine-verifiable
SEO content fix) out of `someday`, or confirm the deferral was intentional. #3265 had zero
comment explaining the `refined` -> `someday` move, and both `someday` and `todo` are
agent-writable lanes (no permission wall blocks moving it directly).

**Why this is NOT the [[decision-needed-triage-task-resolve-not-bounce-2945]] pattern**
2945's ticket asked to close stale duplicate tasks -- a factual/hygiene question, fully
re-verifiable against live data, blocked only by an agent lane-permission wall (agents can't
PUT `obsolete`/`done`). Task 3490's ticket asks whether NOW is the right time to spend effort
on a specific fix versus other priorities -- a resource-allocation judgment call that depends
on information outside the codebase (what else competes for attention, whether the mischaracterization
is worth fixing today). No permission wall blocks the reprioritization itself; the blocker is
legitimacy, not ability. Resolving it unilaterally would mean an agent overriding what might
have been a deliberate (if undocumented) prioritization decision.

**Distinguishing test:** does resolving the ticket require only verifying facts against live
data (2945: are these really duplicates, is the successor really live) or does it require
picking a business priority with no recorded rationale either way (3490: is this SEO fix worth
building now)? The former is agent-resolvable; the latter goes to `needs input` with a full
Decision Proposal (named options, cost/risk of each, a recommendation, and an explicit
A/B question) per the refinement skill's decision-proposal fork -- never a bare diagnosis.

**Also distinct from [[refinement-deliberate-deferral-comment-resolves-to-someday-not-refined-3110]]**:
that pattern applies when a comment ALREADY records a human's deliberate "not now, but before X"
decision -- route straight to `someday` with the trigger condition documented, no needs-input
round trip needed. Task 3490's case is the mirror image: `someday` with NO comment at all, so
there is nothing to encode -- the fork itself is what needs resolving, hence needs input.

## Reuse
When a "why is this stuck in someday/soon/planned" audit ticket arrives: check whether the
target task's someday-move has an explanatory comment. If yes, encode it (3110 pattern). If no
AND the requested action is a reprioritization/business-value call rather than a fact check,
write a Decision Proposal and route to `needs input` -- don't apply the 2945 resolve-it-yourself
precedent just because the lane transition is technically agent-writable.

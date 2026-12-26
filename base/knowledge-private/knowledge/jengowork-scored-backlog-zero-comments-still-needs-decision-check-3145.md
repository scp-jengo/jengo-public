---
name: jengowork-scored-backlog-zero-comments-still-needs-decision-check-3145
description: A JengoWork backlog task can arrive with description + value/effort/intent_confidence already fully set and zero comments - that is not proof it was reviewed for a Decision-Proposal trigger, only that the score fields were populated.
---

# Scored-but-silent backlog task still needs the Decision-Proposal check (task 3145, Lango board)

Task 3145 ("Move Lango to its own hardened host") arrived in `backlog` with a description
already matching the full Definition-of-Ready format (Problem/Solution/Done-when/How to
test/How to review/Technical notes) and `value=21`, `effort=13`, `intent_confidence=82`
already non-null - but zero comments and status still `backlog`, orderindex 0. None of the
LIVE-STATUS GUARD branches fired (no AUTO-BLOCKED marker, no forward-progress race, no
verify-a-fix history to reconcile) because there was genuinely no prior activity trail to
reconstruct - the fields just look like a completed refinement pass that never flipped the
status, with no comment explaining why.

**The trap this avoids:** treating "description well-formed + all three score fields
non-null" as equivalent to "this was fully reviewed and is ready to move to `refined`."
Those are two different bars. The refinement procedure's Decision-Proposal branch
(`refinement-decision-proposal-not-bare-diagnosis-1573`) still has to be evaluated against
the CONTENT, independent of whether the score fields are populated - a prior pass (human or
agent) can fill in value/effort/confidence honestly and correctly while still missing that
the spec's own Technical notes/How-to-review section describes a genuine external-decision
fork.

**What made this one a real fork, not a false positive:** the task's own "How to review"
section explicitly warns that "a shared hypervisor management plane or a shared backup
account" collapses the separation the task exists to create - i.e. the review criteria
themselves are sensitive to WHICH host gets chosen. A quick vault/registry check
confirmed every server already listed there hosts either the portal,
the vault, or another production service - there was no spare, already-isolated host to
point the todo-phase implementer at. That combination (Done-when/review criteria depend on
a choice + no existing resource satisfies it) is what elevates "eventually needs an account"
from an ordinary predecessor/implementation-detail (which stays in `refined`, per
`refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first`) to a real
external-account/credential blocker warranting `needs input` with a named A/B/C proposal,
per the same skill's own explicit carve-out for "an external account/credential" as a valid
non-predecessor-chain reason.

**Reusable check:** before moving ANY backlog task straight to `refined` just because its
score fields are already populated, still read the Technical notes / How to review section
once for an implicit external-resource fork, and do one cheap live check (vault/registry)
for whether that resource already exists. Populated scores are evidence someone did work,
not evidence the refined-vs-needs-input decision was made.

**Relationship to `backlog-already-refined-content-stuck-status-3140`:** that doc (found
mid-session, same board, one task earlier) documents a confirmed, 3x-recurring JengoWork bug
where `description`+`value`+`effort`+`intent_confidence` in one PUT silently fails to
auto-advance `backlog` -> `refined`, leaving a fully-scored task stranded with zero comments
- and its guidance is "verify the spec is accurate, then finish the interrupted work by
sending an explicit status PUT to `refined`." Task 3145 presented with the IDENTICAL surface
signature (full spec, all three scores, zero comments, still `backlog`) and could easily have
been misread as just another instance of that same bug needing the same fix. It wasn't
necessarily just the bug - the content itself carried a genuine, independently-verifiable
external-resource fork. The two patterns are not mutually exclusive (a task can be both
"stuck by the auto-advance bug" AND "should have gone to `needs input`, not `refined`, even
if the PUT had worked") - the auto-advance bug explains why status didn't move, it does not
tell you WHICH status it should have moved to. Always still read the content for a
Decision-Proposal trigger before defaulting to "just re-send the status PUT to `refined`."

See also: [[refinement-decision-proposal-not-bare-diagnosis-1573]],
[[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]],
[[backlog-already-refined-content-stuck-status-3140]].

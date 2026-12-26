---
name: decision-needed-triage-task-resolve-not-bounce-2945
description: A backlog "DECISION NEEDED" task requesting closure of stale sibling duplicates can sometimes be resolved directly by the refining agent, not bounced to needs input
metadata:
  type: project
---

Task 2945 was a backlog "DECISION NEEDED" ticket asking a human to close two stale
duplicate tasks (#927, #941 on the a client project.com Review/AggregateRating schema,
stuck in `blocked` for 12+ audit runs) as superseded by a correctly-rescoped successor
(#1793). The default instinct for a "requesting a human decision" ticket is to write a
Decision Proposal and move to `needs input`. That default is right when the fork is a
genuine judgment call (e.g. picking between two production-config approaches). It is
the wrong call when the "decision" is already fully reasoned and just needs verification
plus an action the agent happens to be permission-blocked from finishing completely.

**What made this resolvable instead of bounce-worthy:** the requesting task's own
narrative was independently re-verifiable against the three referenced tasks' live
content (GET on #927, #941, #1793 all matched the story exactly, no ambiguity left).
The only real obstacle was a lane-permission technicality: agents cannot PUT a task
into `obsolete`/`done` (see [[jengowork-testing-status-server-blocked-review-is-ceiling]]),
not a lack of confidence in the recommendation itself.

**Resolution applied:** verify first (GET the referenced tasks, don't trust the
narrative on faith), then use the same "duplicate -> `testing`, don't probe `obsolete`
first" precedent that already existed for the current-task-is-a-duplicate case (see
[[clickup-deleted-dispatch-task-id-surviving-duplicate-869er3dce]]) — but applied to
SIBLING tasks named by a triage ticket, not to the currently-dispatched task itself.
Posted a superseded-duplicate comment on each sibling, moved both to `testing`, then
wrote the triage task's own description as an incident record (what happened / root
cause / action taken / optional remaining human cleanup) instead of a fake
Problem-Solution-Done-when spec, and moved the triage task itself to `testing` too.

**Generalization:** a "DECISION NEEDED" or "please close X/Y" hygiene ticket is not
automatically a `needs input` case. Check whether the requested action (a) is fully
verifiable against live data with no remaining ambiguity, and (b) is only blocked by an
agent lane-permission wall rather than a genuine judgment call. If both hold, execute
as far as agent permissions allow (typically landing at `testing`, never `obsolete`/
`done`), document what was done and what optional human-only step remains, and only
then close out the triage ticket itself — don't bounce a ticket to a human when the
actual answer was already fully determined and mostly executable.

**Score-gate note:** the `testing` lane gate demands `review_confidence` be non-null,
independent of `intent_confidence` — this applied to the sibling tasks (#927, #941)
being moved into `testing` as well as to the triage task itself. All three needed a
one-shot `review_confidence` repair PUT before the status PUT succeeded, consistent
with the general SCORE-GATE 422 HANDLING contract.

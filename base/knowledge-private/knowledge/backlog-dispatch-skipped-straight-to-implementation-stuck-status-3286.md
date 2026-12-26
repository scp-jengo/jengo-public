---
name: backlog-dispatch-skipped-straight-to-implementation-stuck-status-3286
description: A BACKLOG-workflow dispatch fully implemented and opened a PR without ever writing a refined spec or moving status off backlog - live-status guard must check comments even at the lowest orderindex, not just check "did it advance."
---

# BACKLOG dispatch that skipped refinement entirely and shipped a PR, status never moved

Task 3286 (a client Insights, "Production backup schedule and retention") was dispatched as a
BACKLOG-workType task. A GET showed status still `backlog` (orderindex 1, the list floor) with
the task's ORIGINAL raw description untouched - no Problem/Solution/Done-when sections, no sign
of a refinement pass. The existing LIVE-STATUS GUARD / LOW-END BLIND SPOT playbook primes an
agent to expect this shape only when status has *collapsed back down* to backlog after real
progress (a re-queue bug). This was different: status never moved *at all*, yet `value` (8),
`effort` (3), `intent_confidence` (75), AND `implementation_confidence` (75) were all already
set, and the comment thread showed a full implementation had happened: "Started: PR #1430" then
a detailed "PR #1430 opened and ready for review" comment describing a real found-and-fixed bug
(backup script pointed at a decommissioned server, silently backing up nothing).

A previous session apparently judged the raw description clear enough to skip straight to
TODO-class implementation work, without ever writing a refined spec or moving the status
forward through `refined`/`todo`. `implementation_confidence` being set (a TODO-implementation-
stage-owned score, never a refinement-stage output) is the tell that this happened, distinct
from the ordinary "someone bulk-seeded already-refined content" pattern documented in
[[jengowork-lango-board64-preseeded-backlog-verify-trim-advance-3150]].

**Generalization of the existing LOW-END BLIND SPOT rule**: it's not just "a low orderindex
after a collapse is not proof nothing happened" - a low orderindex that NEVER moved is *also*
not proof nothing happened. Always read the full comment thread before drafting a refinement,
regardless of whether the orderindex looks like a fresh task or a regressed one.

**Resolution used**: did not refine. Verified the PR live (`gh pr view 1430 --json state,...` -
`OPEN`, 0 reviews, not merged) so the task was genuinely mid-flight, not shipped. A human
(the owner) had also posted a substantive follow-up question in the same thread ("are we using
mailchimp?") referring to an open item the PR's own runbook flagged (which channel to use for
backup-failure alerting) - answered it directly (researched: no Mailchimp integration/credential
exists anywhere for a client Insights, recommended ntfy.sh matching the existing WhatsApp-bridge
watchdog pattern) in one consolidating comment, then reconciled status straight to `review`
(matching "PR open, needs a code-review pass" - the standard resting state for that condition,
not `needs input`, since nothing about the open items blocks the PR itself from being reviewed).

See [[backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog]] and
[[backlog-livestatus-guard-mid-decision-branch-950]] - this task sits between the two: real
shipped-PR progress (like the low-end-blind-spot case) plus a live unanswered human question
(like the mid-decision case), but the question didn't block the PR itself, only a downstream
follow-up.

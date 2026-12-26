---
title: Client-board task that is pure message-relay, not a dev spec
source: JengoWork task on a client-requests board
type: pattern
date_integrated: 2026-08-29
tags: [clickup-refinement, jengowork, client-board, needs-input, communication-vs-implementation]
relevance_to_jengo: first documented refinement pass on a client-requests board; clarifies a task shape the existing refinement shortcuts don't cover
---

# Client-board message-relay task is not a dev spec

## Core Claims
1. A client-requests board auto-ingests tasks from a client chat where a client makes requests. The board's own README
   already says these are mostly research, service and information questions, rarely code.
2. One task's body was literally a request to tell two team members that the client thinks the whole app needs to be
   a lot better. This is neither a research/service question NOR a code change request: it is a pure message-relay ask
   with zero concrete content ("a lot better" names nothing).
3. None of the refinement skill's existing shortcuts (already-shipped, external-self-report, test-artifact,
   live-infra-symptom, deleted-dispatch-id) match this shape: the client is known and legitimate, and there is no live
   symptom or PR to check.

## Key Relations
- A message-relay task with no concrete specifics cannot get a real Problem/Solution/Done-when spec: "make the app
  better" has no checkable acceptance criteria, so drafting one would fabricate scope that isn't there.
- Relaying anything to a team member other than the owner is a **communication decision**, explicitly reserved for
  the owner per the standing outbound-messaging guardrail. That guardrail is normally invoked at execution time; this is
  the first case of it applying at **refinement** time: the task ITSELF is the communication ask, not a downstream
  action inside a dev task.
- Because the board that the owner monitors already carries the task's content, posting a plain comment (not a chat
  message) satisfies "inform the owner", but does nothing for informing the other team member, which stays an open,
  human-only action.

## Implications for Jengo
- Treat a client-chat-sourced task as this class when: it is phrased as a request to *tell* a named team member
  something, contains no verifiable technical claim, and gives no specifics an agent could turn into acceptance criteria.
- Resolution: write the Definition of Ready normally (Problem/Solution/Done-when/How-to-test/How-to-review/
  Technical notes) framing the Done-when around "informed" + "specifics gathered" rather than a code change,
  explicitly note in Technical notes that Jengo cannot autonomously message non-the owner team members, post one
  plain-language comment summarizing the finding, and move to `needs input` (not `refined`): the missing piece (what
  "better" concretely means, and how to reach the other team member) is a human action, not a spec gap Jengo can close
  alone.

## Connections to Existing Knowledge
- Uses the existing outbound-messaging guardrail (the owner-only autonomous messaging); see also the analogous pattern
  on the email channel (outbound email send gate).
- Sibling to the refinement skill's "PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE" needs-input trigger family, but
  distinct: those trigger on an open *technical* decision; this triggers on an open *communication* decision
  embedded directly in the task's own ask.

## Actionable Takeaways
- If a second task of this exact shape appears (pure relay, no specifics), consider proposing a sixth SHORTCUT in the
  refinement skill ("CLIENT MESSAGE-RELAY CHECK"); held off this time per the single-observation rule (don't codify a
  protocol change from one instance).

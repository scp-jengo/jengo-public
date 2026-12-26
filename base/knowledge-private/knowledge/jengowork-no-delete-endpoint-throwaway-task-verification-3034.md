---
title: JengoWork has no DELETE /task endpoint — throwaway API-contract verification tasks must be marked, not removed
source: task 3034 (JengoWork board 6, jengo-live-meeting), review session, 2026-09-09
type: discovery
date_integrated: 2026-09-09
tags: [jengowork, clickup-v2-api, verification-technique, review-protocol]
relevance_to_jengo: any review session that wants to verify a code diff's claim about JengoWork API write behavior (e.g. "does task creation honor field X") by round-tripping a real call needs to know cleanup isn't available before creating the test record.
---

# JengoWork has no DELETE /task endpoint — throwaway verification tasks must be marked, not removed

## Core Claims

1. `DELETE /api/v2/task/{id}` on JengoWork returns HTTP 405 (Method Not Allowed) — there is
   no way to delete a task via the API, agent or otherwise.
2. Moving a freshly-created task to an inert status (e.g. `someday`) to get it out of active
   dispatch queues is also blocked for a *brand-new* task specifically: the score gate
   (`missing: ["value","effort","intent_confidence"]`) fires on ANY status PUT away from
   backlog/needs input until those three fields are set, even for a task nobody intends to
   keep. Setting them just to relocate a throwaway task is unnecessary overhead.
3. The practical, low-friction pattern for a throwaway verification task: create it, do the
   check, then POST one comment on it explicitly stating it's a review-session artifact safe
   to delete, and leave it in whatever status it landed in. Name the throwaway task's ID in
   the parent review's own consolidating comment so a human doing cleanup later has a trail.

## Why this came up

Reviewing jengo-live-meeting PR #15 (task 3034) required confirming a specific, otherwise-
unverified claim in the diff: that `POST /api/v2/list/{listId}/task` actually honors an
arbitrary initial `status` field (here, `"needs input"`) rather than silently defaulting
every new task to `backlog` regardless of what's sent. The PR's own AGENT_PROGRESS note
explicitly disclosed this wasn't tested (`fileDraftTask` isn't exported/mockable in the
existing unit suite) — so a live API-level check was the fastest way to close that gap
without waiting for a real meeting to run through the pipeline.

`curl -X POST .../list/6/task -d '{"status":"needs input", ...}'` immediately confirmed the
response echoed back `"status":{"status":"needs input",...}"` — the field IS honored on
creation, not just on later PUT transitions. This directly validated the fix's core
mechanism. The follow-up `DELETE` attempt to clean up 405'd, and a `PUT status=someday`
attempt 422'd on the score gate — both surprises worth recording so a future session doesn't
rediscover them mid-review.

## Implications for Jengo

- Before creating a throwaway task on JengoWork to verify an API claim, expect no cleanup
  path beyond a marker comment. This is a low-cost, acceptable trade — a stray, clearly
  labeled task is cheap; don't let the lack of a DELETE endpoint discourage doing the live
  check in the first place, since the alternative (trusting an untested claim) is worse.
- This same live-round-trip technique generalizes beyond this one PR: whenever a diff's own
  progress notes disclose "this specific behavior wasn't tested because the function isn't
  mockable/exported," and the diff's claim is about a live external API's write behavior
  (not pure business logic), a direct curl against the real endpoint with the same payload
  shape is often cheaper and more conclusive than trying to unit-test around the gap.

## Connections to Existing Knowledge

- Extends the general VERIFICATION GATE / test_confidence framing (code reading and unit
  tests alone don't qualify as "genuinely exercised on a test environment," but a live HTTP
  round-trip does) with a concrete worked example on JengoWork's own API.
- Distinct from `jengowork-testing-status-server-blocked-review-is-ceiling.md`, which covers
  agent-settable status ceilings for REAL tasks being tracked — this doc is about disposable
  verification artifacts, a different concern (cleanup, not permission).

## Actionable Takeaways

- No `DELETE /api/v2/task/{id}` on JengoWork (405). Don't attempt it as a cleanup step.
- A freshly-created task can't be PUT to a non-backlog/non-needs-input status without first
  setting value/effort/intent_confidence (score gate). Don't chase this for a throwaway task
  — just leave it and mark it with a comment instead.
- This technique (live curl round-trip against the real JengoWork endpoint, matching the
  diff's exact payload shape) is a fast, high-confidence way to verify an untested API-write
  claim during review, worth reaching for whenever a PR's own notes disclose exactly this
  kind of test gap.

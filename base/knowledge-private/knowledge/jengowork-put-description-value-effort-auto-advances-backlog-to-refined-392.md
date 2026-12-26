---
title: JengoWork task PUT auto-advances backlog -> refined when description+value+effort land together
source: task 392 (coachingplatform, board 8), 2026-09-05, refinement session
type: discovery
date_integrated: 2026-09-05
tags: [jengowork, taskmanager, clickup-refinement, status-gate, api-behavior]
relevance_to_jengo: changes what a refinement session needs to verify after the description PUT
---

# JengoWork PUT auto-advances status on refinement

## Core Claims
1. On `tasks.a client project.com` (JengoWork), sending `PUT /api/v2/task/{id}` with `description` + `value` + `effort` all populated while the task is currently `backlog` moves its status to `refined` **automatically**, with no `status` field in the payload at all.
2. Confirmed empirically on task 392: GET before the PUT showed `status.status: "backlog"`; the PUT body contained only `name`, `description`, `value`, `effort`, `intent_confidence` (no `status` key); the PUT's own response body already showed `status.status: "refined"`; a fresh GET immediately after confirmed it stuck.
3. This is a genuine server-side behavior, not a client artifact — the same PUT call, re-verified with a separate GET, shows the same result.

## Key Concepts
- **Refinement-gate auto-completion**: the server appears to treat "description present + value present + effort present, while sitting in a backlog-kind lane" as sufficient evidence that refinement is done, and advances the status itself rather than waiting for an explicit `status` PUT.
- This is distinct from (and easy to conflate with) the already-documented verify-gate that *blocks* leaving a refinement lane when `effort` is unset — that gate is a block; this is a forward push.

## Architecture / Mechanism
Unconfirmed from the client side which exact field combination triggers it (description alone? value+effort alone? all three together?) — only the combination actually sent (name+description+value+effort+intent_confidence) was tested. Do not assume any subset reproduces it without testing.

## Implications for Jengo
- The clickup-refinement skill's Phase 5 ("move task to `refined` status when done") still describes the *ClickUp* flow correctly (explicit status PUT required there). On JengoWork specifically, a session that follows the letter of Phase 5 and sends a second PUT with `{"status":"refined"}` after the description PUT is very likely sending a redundant no-op (the status is probably already `refined`) — harmless, but worth knowing so it isn't mistaken for a bug.
- Actual required practice going forward for JengoWork refinement: **re-GET the task after the description/value/effort PUT and read `.status.status` before deciding whether a separate status PUT is still needed.** Don't blindly fire a status PUT and don't blindly assume it's needed — check first.
- This also means the "needs input" routing decision must be made *before* sending the description+value+effort PUT together, not after — if a task turns out to need `needs input` instead of `refined`, sending value+effort in the same PUT as the description may auto-advance it past the lane you meant to leave it in. Practical mitigation: for a `needs input` disposition, either omit `value`/`effort` from the description PUT and set them in a separate follow-up PUT after the status is confirmed at `needs input`, or explicitly re-PUT `status: "needs input"` afterward and re-verify with a GET.

## Connections to Existing Knowledge
- Sibling to `jengowork-testing-status-server-blocked-review-is-ceiling.md` and `jengowork-agent-testing-lane-gate-blocks-status-put-globally.md` (both about the same server's non-ClickUp-identical status gating) — this is the same server surface, opposite direction (push instead of block).

## Actionable Takeaways
- After any JengoWork description+value+effort PUT, re-GET before assuming what status the task is still in.
- If a refinement pass concludes `needs input` rather than `refined`, don't fire value+effort in the same PUT as the description — set status first (or separately), confirm it stuck, then set value/effort.

---

## Addendum (2026-09-06, task 1788, TaskManager/board 3): auto-advance did NOT reproduce with the identical field combination

Task 1788 sent the exact same field combination as task 392 - `name` + `description` + `value` + `effort` + `intent_confidence` all in one PUT, task confirmed `backlog` via GET immediately before - and the PUT's own response body, plus a fact-check, both showed `status.status` still `"backlog"` afterward. A separate, explicit `PUT {"status":"refined"}` was required and succeeded normally.

This falsifies the "same combination always auto-advances" reading of Core Claim #1 above - the trigger is NOT simply "description+value+effort(+intent_confidence) all populated while backlog." Something else differs between task 392 and task 1788 (board/list-specific config? a field ordering/timing quirk? some other unidentified precondition?) that this session did not isolate. Treat auto-advance as **possible but not reliable** - the mandatory practice from the original doc (re-GET after the description/value/effort PUT and read `.status.status` before deciding whether a separate status PUT is needed) already covers this correctly and needs no change; what changes is confidence in Core Claim #1 itself, which should be read as "has been observed once, does not reproduce reliably" rather than "is a confirmed server rule."

## Third data point (2026-09-07, task 1447, board 1): did not reproduce again

Task 1447 sent `name`+`description`+`value`+`effort`+`intent_confidence` together while the task
was confirmed `backlog` via GET immediately before - same non-reproduction as task 1788. Notable
difference from both prior cases: 1447 already had a non-null `implementation_confidence` (92,
set in an earlier session) going into this PUT, whereas task 392 (which DID auto-advance) had no
prior confidence fields set. Not enough data points to confirm "a pre-existing confidence field
suppresses auto-advance" as a real rule, but it's a plausible differentiator worth checking on
the next occurrence rather than treating the trigger as pure chance. Practice is unchanged either
way: always re-GET and fire an explicit `status` PUT when needed.

## Fourth data point (2026-09-07, task 1792, board 3): did not reproduce, and weakens the "prior confidence field" hypothesis

Task 1792 sent `name`+`description`+`value`+`effort`+`intent_confidence` together while the task was
confirmed `backlog` via GET immediately before - same non-reproduction as 1788 and 1447. But unlike
1447, task 1792 had ALL FOUR confidence fields null (`intent_confidence`, `implementation_confidence`,
`review_confidence`, `test_confidence`) going into the PUT - the same "no prior confidence fields set"
state that task 392 (the one case that DID auto-advance) also started from. This is now 3 non-reproductions
against 1 reproduction, and the one differentiator hypothesized after the third data point (a pre-existing
confidence field suppressing auto-advance) does not hold here - 1792 matches 392's starting state exactly
and still didn't advance. No alternative differentiator (board/list config, timing, field ordering) has been
isolated across four sessions. Treat Core Claim #1 as effectively unreliable/rare rather than "usually true
minus one known exception" - the mandatory re-GET-then-explicit-status-PUT practice is the only thing that
actually matters operationally, and needs no further revision.

## Fifth data point (2026-09-07, task 2963, board 2/a client Insights): did not reproduce, matches 392's/1792's clean starting state

Task 2963 sent `name`+`description`+`value`+`effort`+`intent_confidence` together while the task
was confirmed `backlog` via GET immediately before - same non-reproduction as 1788, 1447, and 1792.
Starting state matched 392 and 1792 exactly: all four confidence fields (`intent_confidence`,
`implementation_confidence`, `review_confidence`, `test_confidence`) null going into the PUT. This
is now 4 non-reproductions against 1 reproduction with the "no prior confidence field" starting
state occurring in both the one success (392) and two of the failures (1792, 2963) - ruling out
board/list identity as a differentiator too (392 was board 8, 1792 was board 3, 2963 is board 2,
all three different boards, two different outcomes among them). No differentiator has been
isolated across five sessions on three different boards. Practice is unchanged: always re-GET
after the description/value/effort PUT and fire an explicit `status` PUT when it didn't advance.

## Sixth data point (2026-09-09, task 3009, board 37/JengoMail): did not reproduce, fourth board confirmed

Task 3009 sent `name`+`description`+`value`+`effort`+`intent_confidence` together while the task
was confirmed `backlog` via GET immediately before - same non-reproduction as 1788, 1447, 1792,
and 2963. Status stayed `backlog` in the PUT's own response body; a separate explicit
`PUT {"status":"refined"}` was required and succeeded normally. This is now 5 non-reproductions
against 1 reproduction, across four different boards (8, 3, 1, 2, 37) with no differentiator
isolated. Practice remains unchanged: always re-GET (or just read the PUT's own response body,
which is sufficient and cheaper) after the description/value/effort PUT, and fire an explicit
`status` PUT whenever it hasn't already advanced.

## Seventh data point (2026-09-09, task 3078, board 6/jengo-live-meeting): did not reproduce, and the task's value/effort were already non-null going in

Task 3078 differs from all six prior data points in one respect: `value` (34), `effort` (8), and
`intent_confidence` (75) were ALREADY set (non-null) before this session's PUT - evidence of an
earlier, incomplete refinement pass that set the score fields but never wrote a real description
(the task still held its raw meeting-note body and stayed `backlog`, consistent with the theory
that auto-advance needs a `description` change alongside value/effort, not just their presence).
This session's PUT overwrote `description`+`value`(21)+`effort`(13)+`intent_confidence`(78)
together while status was still `backlog` per an immediately-prior GET - same non-reproduction as
all six other data points; the PUT's own response body showed `status.status` still `"backlog"`,
and a separate explicit `PUT {"status":"refined"}` was required and succeeded normally. This is
now 6 non-reproductions against 1 reproduction. The pre-set-value/effort starting state is a new
variable not previously tested and also did not trigger auto-advance, further narrowing what
Core Claim #1's trigger could be (if it exists at all) without resolving it. Practice remains
unchanged: read the PUT's own response body for `status.status`, and fire an explicit `status`
PUT whenever it hasn't already advanced.

## Secondary observation, same task: demo seed data modelled on a real person

Task 392 (a multi-tenant coaching platform) asked to fill a demo tenant's knowledge base with coaching content. Investigation of the demo seed data found the seeded persona closely modelled on an identifiable real person (real surname, specific real biography, a named real co-presenter), which carries a real likeness/PII risk when the demo is used publicly. A same-day human comment independently asked to make the demo generic. Treat a "make the demo generic" ask as a signal to check any demo/sales-tenant seed data for exactly this pattern (real name + real biography + real named associate).

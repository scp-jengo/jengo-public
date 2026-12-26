---
title: Accepted task moved back by a human with no note - the "Automatic fire retry" label names the replay, not the mover (task 5447)
source: JengoWork task 5447 TODO dispatch, 2026-10-20
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, fire-retry, acceptance, activity-log, human-input, misfire]
relevance_to_jengo: A TODO dispatch for merged + accepted work may be a real human change request with no text; read the activity log for the true mover before treating it as a stale-retry no-op.
---

# What happened

Task 5447 (human-editable confidence scores) shipped via PR #438 (squash 13d0fe1, merged
2026-10-16) and carried `human_acceptance = tested_accepted` (a team member, 2026-10-16 17:38).
On 2026-10-20 the dispatch header read "Transition: acceptance -> execute backlog, moved by
Automatic fire retry (task 5524)" at 08:17Z.

`GET /api/items/{id}/activity` (key from the vault, `taskmanager`) told a different story:
the actual `moved acceptance -> execute backlog` row was by **a team member, channel
`session` (the UI), at 06:50Z** - 87 minutes earlier, with no comment. The first fire for
that move had failed; the retry (task 5524) replayed it at 08:17 and that replay is what the
dispatch header names. So the header is the REPLAY's label, not the originator.

# Why it matters

The 5621 pattern (stale retry slid an accepted task back) is "nobody meant this - verify and
park". Here a human did mean it, at least plausibly (e.g. the acceptance lane's "Changes"
button), but left no text. Treating it as the 5621 no-op would hide a possible change
request; treating it as a fresh spec and building would be guesswork.

# What worked

1. Activity log first (`/api/items/{id}/activity`): who moved it, which channel, when.
2. Verify the merged work is intact on origin/develop (ancestor check, targeted tests in a
   throwaway detached worktree, grep the key symbols, check later commits did not reverse it).
3. Spec-vs-delivery read for gaps (here none: editable badges, provenance, per-board default,
   "Assumed ... counts as N%" hint all present).
4. Park in `execute input`, assign the MOVER, one-line `**What I need from you:**`
   first: "tell me what still needs changing, or move it back to acceptance if it was a
   mistake". No scores touched, nothing built.
5. The server's `[HUMAN-INPUT] ... nobody is assigned` notice is posted the instant the status
   moves, before the assignee PUT lands, so it becomes the newest comment and hides the ask on
   the card. Assign right after the move and repost the one-line ask as a short final comment
   (comments cannot be deleted).

# Related

[[taskmanager-5621-stale-fire-retry-slid-accepted-task-back-to-execute-backlog-duplicate-pr-closed]]
(same lane regression, no human mover there). Transition-context "Moved by" lines should be
cross-checked with the activity log before choosing between "stale retry" and "human change
request".

# Update 2026-10-20 (second dispatch, 09:31Z): the mover bounced it AGAIN, still no note

After the park in `execute input` (ask: "tell me what still needs changing, or move it back to
acceptance"), a team member moved it `execute input -> execute backlog` at 09:31Z (activity row
by channel `session`, no comment) and the TODO dispatch fired for real this time (header: moved
by a team member, not a retry). That is a NEW human act, not a replay, so the first note's
"fires again with no new comment -> post nothing and exit" does not apply. Silence after a
second explicit move leaves a task nobody can see in a backlog lane.

What worked the second time:
1. Deeper audit than the first pass: live deploy check (`GET /api/version` -> `{version, sha}`;
   sha 73fd6199 has 13d0fe1 as ancestor; grep the served `/assets/index-*.js` bundle for the
   feature strings; read-only `GET /api/boards/3/manual-approval-default` -> 200), spec bullets
   vs code on origin/develop, backend filter (Confidence|HumanConfidenceEdit|HumanAcceptDeadEnd|
   SkipAhead) 94/94, frontend TaskDetailPanel 161/161 at the merge commit 13d0fe13.
2. Found nothing wrong with 5447, so finished the execute phase honestly: comment with TL;DR,
   own implementation_confidence re-scored 90 -> 82 (the unexplained double rejection is real
   uncertainty), `PUT status = "execute ready"` -> auto-advanced to `review backlog`. A board-3
   agent at execute backlog may only go to blocked / execute input / execute approval /
   execute ready, so `execute ready` is the only forward move.
3. Reason for forward instead of a second input park: a repeated identical ask cannot work on
   someone who answers with a drag; routing back through review -> testing -> acceptance puts
   the card in the lane whose reject path is the sanctioned way to say what is wrong.

Side finding (not 5447): `TaskDetailPanel.test.tsx` has 3 distinct red tests (reported as 6) in
the "quick lane actions on human-input / human-approval lanes" block on develop 28aa8a2a. They
passed at 13d0fe13 and fail at 514ec4ef (the lane-type prune) and every sampled commit after it;
the live `execute input` lane is typed `human-input`, so the product row works, the fixtures
(untyped 'needs input' lane) are stale. Bisect trap: first-parent samples in the middle of that
range (9ab9b37e, 21b3508a) fail 176/184 because `api.itemRunStatus` was not mocked until a4d2ce5c
- do not read those as the culprit.

## Third dispatch, same day 10:05Z - review lane under the TODO template

After the second dispatch walked the card `execute ready -> review backlog`, the automatic fire
retry (task 5524) replayed that hop and dispatched ANOTHER TODO-template session. The "Description"
line in that prompt ("An agent reviews the linked PR in a fresh context ... moves the task to
deployment") is the LANE description of `review backlog`, not the task's - the card now sits in an
automatic review lane, so the right job is an independent review, not an implementation or a park.

What I did: read the merged diff (13d0fe13) against the spec in a throwaway detached worktree on
origin/develop (28aa8a2a), re-ran the tests (backend confidence/threshold/workflow-action 104/105;
vitest TaskDetailPanel 182/188), checked the live `manual-approval-default` endpoint (200, 90), left
all four scores alone (review_confidence 85 agreed with, implementation_confidence 82 was set 11 min
earlier), commented, and PUT `review ready` - which auto-advanced to `testing backlog` (comment 30336).
Lane map for board 3: review backlog -> review ready -> testing backlog (auto) -> testing ready ->
deploy backlog -> deployed -> acceptance.

New red test, unrelated: `WorkflowActionZonesApiTests.Agent_ReceivesOnlyEnvelopePermittedActions_AndCannotInvokeTheRest`
expects the agent action list without the new `draft` action (stale since the draft column work).

Tooling traps hit: `dotnet test --no-incremental` is an MSBuild "Unknown switch" - build with
`dotnet build --no-incremental`, then `dotnet test --no-build`. The base repo's frontend/node_modules
lacks `@tailwindcss/vite` (vitest cannot load vite.config.ts); junction a worktree's node_modules to
one that has it (taskmanager-5984) and `rmdir` the junction (not rm -rf) before `git worktree remove`.

## Fourth dispatch, same day 10:20Z: testing lane (independent tester)
`review ready -> testing backlog` replay. Built a throwaway server from the live commit 73fd619, ran 44 API + real-Chromium checks (all pass), live monitor-sweep contrast, read-only live checks; test_confidence 82 -> 85; evidence comment 30370; PUT `testing ready` landed in `deploy backlog`. Recipe, routing and traps: taskmanager-board3-testing-lane-pass-moves-testing-ready-lands-deploy-backlog-live-monitor-sweep-contrast-5447.md.

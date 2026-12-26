---
title: A "mirror of X" feature lost X's "none configured -> block" fence, and its own test asserted the opposite (TaskManager DoD, task 5268)
source: task 5268 review of merged PR #303, fix PR #312 (<github-org>/taskmanager)
type: discovery
date_integrated: 2026-10-12
tags: [taskmanager, review, definition-of-done, gate, spec-compliance, rate-limit]
relevance_to_jengo: Review pattern for any task that says "mirrors <sibling feature>"; plus a live-scan trap.
---

# "Mirror of X" lost X's none-configured fence

## What happened
Task 5268 (per-board Definition of Done) says it mirrors the Definition of Ready (5255) and lists
the rule "if no DoD exists, the Execute stage blocks with an explicit error". PR #303 built the DoD
gate, the seed and the CRUD, and gave DoR its none-configured fence (`CheckDorConfigured`), but DoD
got none: `CheckDefinitionOfDone` with zero rows returns null, and a unit test
(`CheckDefinitionOfDone_noItems_returnsNull`) pinned exactly that. The test is correct for the item
check, which made the omission look deliberate; the PR body and the hand-off comment never mentioned it.

Fix (PR #312): `CheckDodConfigured` in `VerifyGateService`, wired into the shared collector. It fires
only when the move enters the Done lane (`TerminalWorkflow.RoleOf == Done`; obsolete is done-kind but
disposal and stays free), only on v2-generation boards (marker lane `prioritization backlog`), and
counts advisory rows as configured.

## Review rule
When a task says "mirrors X": list every behaviour X has (gate, seed, none-configured fence, preview,
all move paths), then grep the new code for each. A test that asserts "empty config passes" for the
inner check is not evidence the outer fence was considered; look for the outer function by name.

## Live-impact check, and the trap in it
Before merging a fence, count how many live boards it would hit (here: boards with the marker lane).
A first scan loop used `except: continue`; the server rate-limited with 429 and 33 of 79 boards were
silently skipped, so "only scratch board 90 is v2" was unproven. Counting readable vs total exposed it;
the rescan with backoff (1 s spacing, retry on 429) confirmed it. A scan that cannot say how many items
it actually read must not be quoted as a negative.

## TaskManager gate order for an agent moving review -> testing
`PUT /api/v2/task/{id}` with `status=testing` first returned 422 `{gate: comment, missing: [comment]}`:
the mover needs its OWN comment on the task before the move (post the verdict comment, then PUT scores +
status together). Same rule as review -> to-do in task 5269.

## Connections
- knowledge/taskmanager-review-stage-5269-negative-test-gate-masking-deploy-gate-opt-in-release-deploy-outage.md
- knowledge/jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md
- docs/checklist-gates.md in the taskmanager repo documents both gates and both fences.

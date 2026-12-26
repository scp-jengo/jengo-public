---
title: TaskManager - an approved confidence hold was never remembered, so the monitor and the next agent write re-held it; fix = accepted score per score FIELD (task 5540, PR #344)
source: JengoWork task 5540 (TODO dispatch); meeting GF4ODY 2026-10-14 (the owner: 42 tasks re-appeared right after he approved them); tasks 5522, 5531, 4454, 5142; <github-org>/taskmanager PR #344
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, advance-hold, confidence-monitor, intent-confidence, approve, 5522, 5531, 5540, human-attention-view, sqlite-ddl]
relevance_to_jengo: the human-attention queue's Approve button is only trustworthy if the approved score is remembered. Read before touching ConfidenceAutomationService.cs, the approve endpoint, or anything that writes AdvanceHoldStage.
---

# What the owner saw

Bulk "Approve" in the human-attention view cleared 42 holds; they were back in the queue within minutes for the same low confidence score. Approve only cleared `AdvanceHoldStage`/`AdvanceHoldReason`. Nothing stored WHICH score was accepted, so two things re-judged the same score:

1. `ConfidenceMonitorBackgroundService.SweepBoardAsync` (every 300 s): skips only tasks with an ACTIVE hold, so a prior-stage score still under the threshold re-held the task (no map edge) or sent it back (review -> todo, task 5142: 37 s after the approval).
2. `ConfidenceAdvanceService.OnConfidenceSetAsync`: an agent writes its honest score every dispatch; the same below-threshold value parked the task again.

Same root cause as the planned task 5522 and the "approvals are not remembered" item of 5531; a human forward lane move had the same hole (task 4454: review -> deployment, held again a minute later).

# The fix (PR #344)

- New table `ConfidenceAcceptances` (WorkItemId, Field, Score, Via approve|move, AcceptedByUserId, AcceptedUtc), unique (WorkItemId, Field), FK cascade. Boot DDL `CREATE TABLE IF NOT EXISTS` in Program.cs next to BoardStageThresholds (EnsureCreated never alters an existing DB).
- Keyed by the score FIELD, not by stage: intent_confidence judges BOTH Prioritize and Refine, so a stage-keyed acceptance would leave the other stage free to hold the same intent score on the next sweep (tested).
- Valid only while the stored score still equals the accepted value. A write of a different value revokes it (`RevokeChangedAsync`, runs first in `OnConfidenceSetAsync` for any actor), so 74 -> 85 -> 74 is judged again.
- Recorded by: the approve endpoint, and `TransitionEventService.RecordTransitionAsync` when a human moves a held task "on" (`IsContinuation`: both lanes on the backward map, step to >= step from). A backward move (rejection) or a parking move records nothing.
- Honored by: the sweep (skip) and the write-time hold (`Outcome.Accepted`).
- Approve also makes the forward move when the hold sits in its OWN stage lane (`OnHoldApprovedAsync`, gates evaluated as the approving human, best-effort, no routing notice on refusal). A monitor hold (prior stage) moves nothing.

# Traps seen in this session

- Another process posted an "Implementation summary (moving to review)" comment on the task 20 minutes in, claiming a fix that "writes the confidence score up to the threshold" (gaming the gate) and set implementation_confidence 78 - no branch, PR, worktree or file change existed anywhere (checked agents API, `git branch -r`, `find -mmin`). A comment is not evidence of work; verify the repo before trusting or building on it.
- Scoring 78 had been pre-set server-side; the session's own honest value overwrites it.
- Human move todo -> review is refused by the comment gate unless THE HUMAN commented in the lane (`HasQualifyingCommentAsync` reads ActivityLogs of action Commented by the actor; the approve verdict comment is a TaskComment, not that) - so approve-advance from to-do mostly answers "blocked by the comment gate" and keeps the approval.
- Test-writing: a negative assertion `DoesNotContain("sent back")` matched the new approval comment's own text ("will not be held or sent back"); use a text unique to the thing being excluded ("sent back from"). A human backward move needs a human comment first (comment gate).
- Mutation check (disable the sweep skip + the write-time check): 4 of the 8 new tests fail, restore -> pass. Do this before trusting regression tests.

# Not done / left open

- Holds that were approved BEFORE this deploy have no acceptance row, so each needs one more Approve (a later change could backfill from the "[CONFIDENCE] advance hold approved (...)" comments).
- 5531 (early intent hold) stays as written; its blocker 5522 is covered by this PR - the 5522 ticket should be closed against PR #344 by a human/planner.
- Threshold changes do not revoke acceptances (score-only validity).


# Update 2026-10-14, round 2 (TODO re-dispatch after the owner: "the tasks that i approve keep coming back ... they dont advance")

- **A sibling PR (#362, task 5522) merged the same idea first** (table `AcceptedConfidenceScores`, keyed per STAGE) and left #344 CONFLICTING in 7 files. Resolution that worked: commit the dirty worktree as a checkpoint, `git merge origin/develop`, take develop's side for every data-model file (Entities, AppDbContext, Program.cs), drop the own table, and re-apply only the deltas on top of develop's helpers. One mechanism, smaller diff, the reviewed code stays reviewed.
- **Deltas worth keeping over #362** (each mutation-checked: disable it, a test must fail):
  1. *Field sharing.* `intent_confidence` judges Prioritize AND Refine. A per-stage row written at Prioritize leaves the monitor free to hold the same intent score again at Refine as soon as the task sits further on (the bulk-approve test fails without this). `AcceptScoreAsync`/`ClearAcceptedScoreAsync` now write/clear every stage of the same field (`StagesOfField`).
  2. *Revoke on a changed write.* 74 accepted -> 85 -> 74 must be judged again; #362 only cleared on a backward move or a fresh hold. `RevokeChangedAsync` runs first in `OnConfidenceSetAsync` (ExecuteDelete, no save needed).
  3. *Sideways human move* (to-do -> busy, same map step) counts as "go on" (`IsContinuation`: step to >= step from), task 4454.
  4. *Approve moves the task on* (task 5546) via `OnHoldApprovedAsync` -> `TryAdvanceAsync(byHuman: true)`; the approval writes an ActivityLog `Commented` row so the comment gate does not refuse the move out of review/feedback.
- **Cosmetic trap in #362's write-time branch:** an agent re-writing an accepted below-threshold score is sent through `TryAdvanceAsync`, whose comments said "55 >= threshold 80". Wording now derives from the real comparison ("(accepted by a human)").
- **Check the live build before reading a "still broken" report.** `GET <internal-url>` returns `{"version":"489","sha":"..."}` with no auth quirks. At 15:12 UTC the live sha was `cca15d9` (before #362), so the complaint described the unfixed bug, not a flaw in the fix; by 15:45 UTC it was `758d56d` (develop incl. #362). A comment on the task claiming "fix deploying, sha b484a7c" came from the shared the owner-account key and did not match: comments from that key are not evidence either way.
- **Board 3 move chain for an agent:** todo -> review is refused (403 "not in the allowed transitions configured for this lane"); todo -> busy works, then review needs a comment posted AFTER entering busy (422 gate `comment`), then PUT score + `review` together. See `jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md`.
- Test shape that proves the user-visible symptom: drive bulk Approve through `GET /api/boards/{id}/human-view` (columns.approval cards with kind `hold`), approve each id with one POST, run `SweepAsync()` twice, assert no hold card returns and the own-lane tasks advanced.
- Spec step 2 of the task ("write the confidence score up to the threshold") was deliberately NOT implemented: it falsifies the agent's honest score; the stored acceptance gives the same outcome. Said so in the PR body and the ClickUp comment.

---
title: TaskManager advance hold (5265) refuses every agent forward move, so a held task loops in `review` until a human clears it (task 4454, watchdog)
source: JengoWork task 4454 (TaskManager "Fix task count mismatch between overview and lane views"), PR <github-org>/taskmanager#316, 2026-10-13
type: pattern
date_integrated: 2026-10-13
tags: [taskmanager, advance-hold, confidence-monitor, 5265, 5275, watchdog, review-loop, feedback, crlf, agent-progress-merge]
relevance_to_jengo: a watchdog (or review agent) that approves and merges a held task still cannot move it to `testing`; the loop only ends when the task is parked and a human clears the hold. Knowing the tell saves a full log-diving pass.
---

# The case

Task 4454 reached `review` with PR #316 open. The cumulative loop counter fired (3 dispatches) and the watchdog was sent. Nothing was wrong with the *work* beyond two small things (below); the loop was a **hold**.

# Mechanism (ConfidenceAutomationService / TransitionEventService, tasks 5265 + 5275)

1. The TODO agent wrote `intent_confidence` 75 (< threshold 80). The confidence monitor looked for a backward edge from `review` to `Prioritize`, found none, and called `HoldAsync`: it sets `WorkItem.AdvanceHoldStage` / `AdvanceHoldReason` and posts `[CONFIDENCE] ... dropped to 75 < threshold 80, but no backward-map edge from review back to Prioritize. The task stays in 'review' and is held for human review.`
2. `ConfidenceAutomationService.CheckAdvanceHold` then refuses every **agent forward** move: `PUT status=testing` -> HTTP 403 `{"err":"this task is held for human approval (intent_confidence 75 < threshold 80); agents cannot advance it until a human approves ..."}`. Backward moves and parking (`feedback`) stay open.
3. Only a human clears it: approve/reject in the task panel (`ResolveAdvanceHold`, 403 for agent users) or ANY human lane move (forward = implicit approval; centralised in `TransitionEventService.RecordTransitionAsync`, `isAgent:false`).
4. So each review dispatch approves, cannot advance, and leaves the task in `review` -> re-dispatched -> ProcessCount keeps growing -> watchdog.

# The tell (cheap, do this first)

- `GET /api/v2/task/{id}` exposes `advance_hold_stage` / `advance_hold_reason` (non-null = held). Last comment is a `[CONFIDENCE] ... held for human review` notice.
- No `ClickUpTask_REVIEW` agent log carries the task id after the TODO run (the log header is `Task: <title> (<id>)`; header-grep the last few hundred logs, a body grep matches the id by accident everywhere).

# What the watchdog should do

- Do all code-side work anyway: a merge is not an "advance" (I verified PR #316 and squash-merged it; the human then needs ONE action instead of two).
- Do NOT raise your own score to dodge the hold - it does not clear the hold (only a human action does) and it is gaming the gate.
- Try the forward PUT once to capture the exact 403 text, then park: `review -> needs input` is a closed transition on TaskManager board 3 (403 `not in the allowed transitions configured for this lane`, same as [[jengowork-review-held-for-human-signoff-needs-input-closed-from-review-use-feedback-4878]]); `feedback` returned 200 here.
- One comment with the A/B decision (approve the hold / move to testing yourself, or reject and say what is wrong) plus the evidence that resolves the low-intent doubt.

# Two incidental findings from the same session

- **CRLF whole-file churn made the PR unreviewable.** The TODO session committed 3 frontend files and a new test file with CRLF in an LF repo: diff +1988/-1835 for a ~175 line change. A review session noticed (created a `review/...-eol-fix` worktree, converted the working tree) and died uncommitted ~50 min before the watchdog (no log, no commit; worktree mtimes frozen). Fix = binary CRLF->LF on exactly those files, commit, push. Related: [[python-text-mode-patch-script-converts-lf-repo-to-crlf-whole-file-diff]], [[python-write-text-mode-crlf-silent-diff-explosion-4150]], [[committed-dist-crlf-only-diff-noise-before-staging]]. Counting trap: in PowerShell `git show X:f | Out-String` joins lines with CRLF, so every file looks CRLF (base showed 512 "CR"); count bytes with Python on `gh api -H "Accept: application/vnd.github.v3.diff"` output, or `git show` read via `subprocess` (`capture_output`).
- **`AGENT_PROGRESS.md` tail conflicts repeat on a busy develop.** The branch went `MERGEABLE` -> `UNKNOWN` -> `CONFLICTING/DIRTY` twice within 15 minutes because other PRs (5354, 4490) appended to the same file tail. Resolution each time: strip the marker lines but keep every entry (the repo uses diff3 style, so there is also a `||||||| <sha>` line - my first strip missed it; grep for `^<<<<<<<|^=======|^>>>>>>>|^\|\|\|\|\|\|\|` before `git add`), confirm the diff against the first parent is pure `+`, rebuild + rerun targeted tests, push and merge in the same minute.
- **Live proof of a capped-page undercount:** page `/api/tasks?pageSize=500&page=N` to the end (5,208 rows, 74 boards visible to the agent key), `Counter(swimlaneName)` of page 1 vs all pages: page 1 covered 5 boards, `refined` 0 vs true 6, `testing` 0 vs 378, `acceptance` 0 vs 40. This reproduced the reporter's "0" exactly and removed the intent doubt that had caused the hold.

# Reuse

When a task is stuck in `review` with a recent `[CONFIDENCE]` comment, read `advance_hold_*` on the task before anything else. Finish the code (merge when verified), park on `feedback`, hand the human a single approve/reject decision. Clearing the hold is never an agent job.

Related: [[taskmanager-5374-editor-lane-fixed-at-open-empty-lane-pane-pr321-and-advance-hold-blocks-busy-to-review]] (same hold seen on a busy -> review move), [[taskmanager-e2e-pipeline-4490-confidence-autoadvance-drops-review-evidence-and-deployment-lane-let-agents-skip-testing]] (the confidence monitor that sets holds).

# Update 2026-10-16 (watchdog-4967): three corrections to the 4454 playbook

Task 4967 (TaskManager work profile page, PR #429) hit the same hold family, one stage later. Facts the 4454 version of this note got wrong or left out:

- **Holds are per score, not per task.** the owner approved the intent hold (55) and the implementation hold (78) on 4967; the review agent then wrote review_confidence 78 and the monitor raised a THIRD hold at stage `review`. Each approval only covers the value it judged (task 5522), so a task with several sub-80 scores can need one human click per pipeline stage. Read `advance_hold_reason` for WHICH score, do not assume the earlier approval still counts.
- **The `input_summary` gate (task 5426) also guards `feedback`.** The 4454 note says `feedback` returned 200; on 2026-10-16 `PUT status=feedback` returned 422 `{"gate":"input_summary"}` until the newest comment led with `**What I need from you:** ...`. So the right order is: ONE comment that leads with that line (A/B decision collapsed in <details>), THEN the `feedback` PUT. The prompt used to say PUT first, comment after, which costs a failed PUT and an extra comment. Fixed in jengo-agi BuildWatchdogPrompt item D (commit 78f3da1).
- **A merge by the review agent does not clear the loop.** The review session squash-merged PR #429 (129c7d2) and then could not move the task: the `testing` PUT is a 403 ("held for human approval (review_confidence 78 < threshold 80)"). The watchdog's job is only verification (PR MERGED, PersonWorkQuery.cs and PersonProfilePage.tsx present on develop HEAD, develop 7 ahead of the merge commit) + park + one human ask.

Structural follow-ups for the repeating pattern were already filed by the earlier session: TaskManager 5669 (approving a hold must resume a parked task), 5670 (a human forward move must accept low scores), Jengo AGI 5668 (leave a held task in its lane).

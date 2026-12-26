# TaskManager 5412 - "Needs human attention" view (PR #338): inline Approve guesses a workflow action, inline Changes strands the task

Reviewed 2026-10-14 (review dispatch, run-c574eef68cfe). Verdict: CHANGES REQUESTED, task back to todo, review_confidence 40 / test_confidence 30.
Related: [[taskmanager-5408-board-views-epic-design-picture-sync-4-columns-not-5-strip-not-column-spec-only-held-at-70]] (the spec), [[taskmanager-5142-sign-off-gate-vs-default-dod-human-row-locks-accept-zone-only-a-post-merge-browser-run-saw-it]] (same lesson: only a browser/real-instance run sees what the suites cannot), [[review-move-all-loop-stale-closure-overwrite-and-flex-shrunk-banner-taskmanager-4978]].

## What was right
Layout/labels/summary line, server-side counts (chip arithmetic holds: header N = sum of chips minus obsolete = sum of the 4 columns on a seeded board), stage chip filter, EN+NL, hold Approve, Accept (verdict only, task joins its release bundle), Ship (per-task refusals shown, DoD "Test confidence is scored" surfaced), phone layout (no overflow, buttons reachable). API 2021/2021, vitest 709/709, tsc + vite clean on the merged state.

## What was wrong (both reproduced on a scratch instance, neither visible to the PR's own tests)
1. **Approve on a card without an advance hold = "first forward workflow action that is available"** (`HumanAttentionView.approveCard`). The catalog order is prioritize, schedule, refine, quote, plan, execute, accept, obsolete, so the guess lands on:
   - fully prepared task in `quotation approval`: `quote` -> moved BACK to `quotation backlog` (200 OK). Approve = silent opposite.
   - task in `prioritized`: `schedule` has 3 destinations -> 400 "has several destinations; pass targetSwimlaneId", shown raw in the banner.
   - incomplete quote: `accept` -> 400; `obsolete` (next in order) works when invoked directly and proposes obsolescence.
   Rule: an inline button whose label promises one specific transition must not be resolved by searching the action list for "something available". Let the server name the action+target per card, or do not render the button.
2. **Changes = set `human_acceptance = changes_requested` + comment, no move.** The task stays in `acceptance`, falls out of every column (the classifier only knows not_reviewed and accepted), and acceptance is not an automated lane, so nobody and no agent owns it. The platform's confirmed edge is Accept -> Plan (`BackwardTransitionMap (Accept, Plan)`, action `back_to_plan`, comment required from the mover; ActivityLogger resets the verdict on the move).
3. (small) Release bundles grouped by `MergedInVersion` string across boards: the value is the commit count of the task's own repo, so "435" on two boards is two releases; one Ship at home scope moved both boards' tasks. Also string-sorted versions.

## How to probe this class quickly (5 minutes, no browser needed)
- Boot the API on a scratch DB (`ASPNETCORE_ENVIRONMENT=Development`, `ConnectionStrings__Default`, `--contentRoot <Api dir>` or the SPA 404s, and set `JengoAgi__BaseUrl=http://<ip-address>:9` - the default points at the LIVE coordinator on localhost:8199).
- For each approval-lane task: `GET /api/items/{id}/actions`, take what the UI would pick, then `POST /api/items/{id}/actions/{key}` and read where it lands. Prepare the task fully first (description, quoted cost) - an unprepared task hides the wrong-direction case behind a 400.
- Comments go through `POST /api/v2/task/{id}/comment {comment_text}`; `/api/items/{id}/comments` is a 405 (my own seed silently failed on it).
- `dotnet test` does not take `--no-incremental`; build first (`dotnet build --no-incremental`), then `dotnet test --no-build`.

## Not blocking, noted
Default-view flip deferred to #5416 (its Done-when covers it); bundle "Hold" is client-side only; on untyped boards a task in the default template's `feedback` lane (Review KIND) is in no column because the fallback is `LaneExecutionModes` (feedback KIND); the release column is not filtered by stage chips.

## Resolution - fix round (todo dispatch run-0229fcb9b54a, 2026-10-14, PR #338 head e80265b)
Fixed on the same branch (no new PR), task back to review, implementation_confidence 85 -> 76. Server decides, client never guesses:
- **Approve**: `CardDto.ApproveAction` is resolved in `HumanAttentionController.ResolveApprove`: (1) a typed human-approval lane (5397) -> the ONE `ready`-typed lane with the same `PhaseId` (a plain move there makes the central ready-advance hook send the task on to the next phase backlog = "Approve to send to Refine/Planning"); (2) the pinned `quotation approval` lane -> action `plan` (`ResolveTargets` must yield exactly one lane); (3) else null and the card shows only Change. The scheduler hub (`prioritized`) has three destinations and NO stored proposal, so an untyped board gets no Approve there; on board 3 after the lane-type script the typed Schedule approval lane (1636 -> ready 1630) gets one.
- **Changes** = `invokeWorkflowAction(id, 'back_to_plan', { comment })`. The Planning lane's DoR (description + quoted cost) must hold: a delivered task has both, my first seeded test task did not and got a correct 422, so seed realistic tasks.
- **Bundles** per (board, version) from one shared `ClassifyAsync`; Ship needs `boardId`, re-validates every task fresh (`ChangeTracker.Clear()` per task, so one concurrency failure cannot poison the rest and a held/changed task is refused with a reason) and runs `WorkflowActionScopes.CheckMove`. The release chip owns the release column, so a chip filters all four columns.
- Proof: API 2029/2029, vitest 717/717 (10 of the 15 view tests fail on the old view), `scripts/verify-5412-human-attention.py` 22/22 in a real browser on a scratch instance.

### Traps hit in the fix round
1. **The Edit tool rewrote a stray CR in ANOTHER session's line of `AGENT_PROGRESS.md`** (one `-`/`+` pair in the diff, so not a pure addition) - invisible in the editor, caught only by `git diff HEAD~1 -- AGENT_PROGRESS.md | grep -E '^-[^-]'` after committing. Repair: rebuild the file as the previous commit's bytes + the new entry (python, binary mode) and amend the still-unpushed commit. Check the diff against the previous commit, not against the index.
2. oxlint `react(set-state-in-effect)`: an `async` load (`try { await ... setState }`) called from `useEffect` warns; the same load written as a `.then()` chain does not.
3. TaskManager board 3 refuses `todo -> review` ("not in the allowed transitions"). Hop `todo -> busy`, post a comment AFTER entering busy (the comment gate wants one written by the moving agent), then PUT `review` + `implementation_confidence` in one PUT.
4. The reviewer-side comment "fix round is running now" came from a session on another host (`E:/projects/_wt` does not exist here). Check for a live worktree/process, then `git fetch` the branch right before every push; there was no collision.

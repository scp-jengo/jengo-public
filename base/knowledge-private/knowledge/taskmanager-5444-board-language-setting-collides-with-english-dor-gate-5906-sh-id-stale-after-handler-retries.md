# Board language setting (5444) collides with the English DoR gate (5906); the sh- handler id goes stale after retries

Date: 2026-10-22. Task: JengoWork 5444 (board 3, refinement backlog handler, run 419). Third refinement pass on an already-refined card.

## 1. A "re-verify the spec" pass must look at what merged since the last verification

Passes 1 and 2 (2026-10-20, 2026-10-21 16:43Z) judged the spec Definition-of-Ready-complete. At 2026-10-21 18:30Z PR #679 (task 5906) merged a new DoR row, `description_in_english` (`DorCheckTypes.DescriptionInEnglish`, evaluated in `VerifyGateService.DorCheckPasses` with the Dutch stop-word detector `IsDescriptionInEnglish`). It is seeded by `DefaultBoardFactory` on NEW boards, and open PR #690 backfills it onto all existing boards. A per-board content-language setting that lets a board write Dutch would have been contradicted by that gate: a Dutch description could never leave refinement on an `nl` board.

How it was found: `git log origin/develop --oneline -i --grep language` plus `git grep -i english origin/develop -- 'TaskManager.Api/*.cs'`, then `gh pr list --state all --search "language"`. The earlier sessions had verified symbols in the spec, not what had landed in the same area since.

Fix recorded in the card (new step 5 + Done-when + test + review bullet): copy the task-5539 pattern in `VerifyGateService.CollectChecklistGateViolationsAsync` (lazy `Boards` lookup only when a matching DoR row exists, drop `has_quoted_cost` when `QuotationEnabled` is false) to drop `description_in_english` when `Board.Language != "en"`. The detector and the seeding stay untouched; the row stays on the board so switching back re-arms it.

General rule: when a card adds a per-board switch, grep the target repo for every existing global rule in that domain (gates, seeded checklist rows, prompt text, guards), not only for the symbol being copied.

## 2. The sh- correlation id stops working once the run has retried

`handler-runs` showed run 419 at attempt 3 of 3 (queued 18:12:38, last attempt 18:15:41) while the session was still verifying. `report_handler_outcome` with the `sh-` id from the newest `dispatched` event (18:12:38, attempt 1) answered 404 "no handler run on this task has that correlation id; a retry issues a new one, so use the id of the latest contract". No newer `dispatched` event was written for attempts 2 and 3, so the current id is not reachable from the activity log. A refinement session that runs longer than about 2-3 minutes therefore loses the id it read at the start (the earlier note that the sh- id "works" holds for fast runs such as 6031 and 5968).

Practical order for a handler session: read the activity log, do the work, re-read `get_task_activity` and `handler-runs` right before reporting; use the newest `sh-` id; if the call 404s, fall back to ONE outcome comment with a `[Handler outcome - <lane>: completed]` footer and do not move the task. Task 5958 tracks the root cause.

Related: jengowork-handler-sh-correlation-id-is-in-activity-dispatched-event-report-handler-outcome-works-5968.md, taskmanager-verify-gate-must-cover-every-swimlaneid-mutator.md.

## 3. Sizing note

Effort was 2 on a card that touches about 20 files over two repos (TaskManager entity, boot ALTER, controller, v2 list, DoR filter, settings UI, i18n; jengo-agi resolver, prompt builders x5, guard x7 call sites) and three test suites. Set to 8 (the "hours" bucket); the earlier task 5906 (one gate, one repo) carried effort 5.

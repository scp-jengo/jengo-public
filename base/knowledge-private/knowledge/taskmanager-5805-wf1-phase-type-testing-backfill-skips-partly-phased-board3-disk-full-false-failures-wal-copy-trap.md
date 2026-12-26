# TaskManager 5805 (WF-1 phase_type) - testing-lane run: what held, what to watch

Date: 2026-10-18. Dispatch: testing lane, fresh tester. PR #515 merged as 21b3508 on develop. Outcome: stayed in `testing`, test_confidence 60.

## What the run proved (local instance of develop over a real old-schema DB)
- Method that worked: build the pre-PR parent (`21b3508^1`) in a second worktree, start it on a fresh SQLite file to get a genuine old-schema DB, seed PhaseName lanes with SQL, copy the file, start the develop build over the copy. This tests the startup self-heal (`ALTER TABLE ... ADD COLUMN` + `PhaseBackfillService.Run`) the way a deploy does, which the xUnit tests (fresh schema) cannot.
- Local run recipe (no IAM): `ASPNETCORE_ENVIRONMENT=Development`, `ConnectionStrings__Default="Data Source=<file>"`, `ASPNETCORE_URLS=http://localhost:<port>`; sign in with `GET /api/auth/login` and keep the cookie (Auth:DevUser). Stop servers by the listening PID (`Get-NetTCPConnection -LocalPort`), never by image name.
- Ready-lane hop A/B: moving a task into a ready lane with a direct POST /move is refused by the scheduling-graph policy; instead POST /api/items straight into the ready lane WITH scores (value, effort, urgency, intentConfidence all set, else 422 scores gate) and set `ReadyLaneSweep__IntervalSeconds=30 ReadyLaneSweep__GraceSeconds=0` so the sweep advances it within ~40 s. Read the result with GET /api/boards/{id}/items.
- Result: backfill creates one phase row per distinct trimmed/case-insensitive PhaseName, SortOrder = min(lane.SortOrder), lanes linked, types mapped; hop targets identical before/after; skip-ahead moves a task past a phase with no backlog lane (old build strands it); restart adds no rows.

## Trap 1 - the "skip boards that already have phase rows" guard misses the one live board that matters
`PhaseBackfillService.Run` skips any board with at least one WorkflowPhase row. Live board 3 (read-only GET /api/boards/3/phases and /swimlanes) already has two hand-made rows (Prioritize sort 10, Schedule sort 20) and only 2 lanes linked, so the backfill will leave its other PhaseName lanes unlinked and create no Draft/Plan rows. The PR's own board-3 test mirrors board 3 WITHOUT those rows. Lesson: when a migration is "idempotent by skipping already-touched parents", compare the guard with the live data shape (cheap read-only GETs) before trusting a fixture that mirrors only the clean case. Better rule for a follow-up: per lane, match an existing phase by name or create one; skip nothing per board.
Smaller gaps seen in the same run: boards created after startup get no phase rows until the next restart; a phase rename does not refresh lanes' PhaseName cache; PUT treats null as "untouched" so configJson/thresholdOverride cannot be cleared.

## Trap 2 - a full disk produces hundreds of false test failures
First full-suite run: 638 failures, 423 of them "disk full / not enough space" and 112 more JSON/IO fallout. Host C: had ~0.5 GB free (shared, swings). The `trx` logger alone wrote 247 MB because every test captures EF logging. Fix that worked: set `TMP`/`TEMP` to a private folder, use `--logger "console;verbosity=minimal"` (no trx), delete the folder after; rerun gave 2833 pass / 68 fail. Prove "pre-existing" by running the failing classes on the parent commit and diffing the sorted failure names (identical 68 = not this PR). Develop is red on 68 tests in 15 classes at 24a081a, not only Phase3EndToEnd.

## Trap 3 - SQLite WAL files make a copied .db lie
Copying `x.db` over `y.db` while `y.db-wal` still exists replays the OLD wal onto the new file (old test rows reappear). Deleting a `-wal` of a killed server drops its committed-but-uncheckpointed writes (the "backfilled" DB looked un-backfilled). When A/B-testing from a snapshot: delete the target's `-wal`/`-shm` before copying, and never delete the wal of a DB whose state you still need.

## Deploy lag check
`GET <internal-url>` returns `sha`; `git merge-base --is-ancestor <merge-sha> <deployed-sha>` tells whether a merged PR is live. On 2026-10-18 the live sha (c388107) predated #515 by 22 commits, so a "test on the test environment" run can only be a local instance until the next deploy.

Related: [[taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move]], [[taskmanager-approved-hold-returns-task-to-todo-hop-todo-busy-review-lands-4969]].

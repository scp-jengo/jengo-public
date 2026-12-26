---
title: TaskManager 4968 / PR #283 (who-needs-to-know routing) - merged with review fixes; CRLF flip, check-then-act dedupe race proven by a revert-the-fix run, and why a merged slice goes back to todo
source: JengoWork task 4968 (board 3, TaskManager), REVIEW dispatch 2026-10-07
type: pattern
date_integrated: 2026-10-07
tags: [taskmanager, review, routing, notifications, race-condition, crlf, web-push, scratch-instance, jengowork]
relevance_to_jengo: any review of a notification/dedupe feature with more than one trigger path, any TaskManager PR edited by an agent whose tool writes CRLF, and the verdict for a task the implementer shipped as "slice 1"
---

# 4968 / PR #283 - routing core: merged as 49884ab after three fixes on the branch; task -> todo (UI slice left)

review_confidence 65 (was 70), test_confidence 68 (local scratch instance only; web push never exercised, no VAPID).
The backend was sound: single `RoutingEvent` contract, recipients only from `ResponsibilityQueries`, per-person
dedupe, held list, audit. The Done-when lines about an in-app inbox and a visible held list had no UI at all (API only),
so the task went back to `todo` after the merge rather than to `testing`.

## 1. The PR commit flipped four LF files to CRLF (3983+/3352- for a 433-line change)
`AppDbContext.cs`, `Program.cs`, `ActivityLogger.cs`, `WebPushSender.cs` were LF on develop and CRLF in the PR commit;
the new files were LF. `git diff -w --ignore-cr-at-eol --stat` showed the real 631 lines. 20+ other PRs are open
against `Program.cs`/`AppDbContext.cs`, so shipping it would have conflicted with every one. Same family as
[[taskmanager-resumed-wip-pr-head-has-crlf-working-tree-lf-grep-cr-false-negative-4376]]; the tell is `gh pr view
--json files` showing additions ~= deletions on files whose real change is a handful of lines. Count `\r\n` with Python
(a bash `$'\r'` in the tool call breaks the shell, see [[bash-tool-heredoc-odd-single-quote-count-unexpected-eof]]),
convert with a 6-line script, then `git diff --stat origin/develop...HEAD` must show 0 deletions.

## 2. Check-then-act dedupe + three triggers = duplicate notices (real, not theoretical)
`DeliverAsync` does: query "already notified" -> push (slow I/O) -> save deliveries. Three paths reach it: `SubmitAsync`
(inline), the 10 s background sweep (it loads its pending batch up front, so it holds stale copies), and an approver's
release. Fix: one static `SemaphoreSlim` around process/decide, then `Entry(ev).ReloadAsync()` and re-check
`Status` after taking it.
**Proving the regression test guards the fix:** write the test (4 overlapping `POST .../release` via `Task.WhenAll`,
expect 1 success + 3 x 404 + 1 delivery), then `git show HEAD:<file> > <file>` to put the ORIGINAL service back, rebuild,
run it 4 times: 4/4 runs failed ("expected 1, actual 4" successful releases). Restore the fixed file from a copy kept
outside the worktree and re-run. A concurrency test that was only ever seen green proves nothing.
A sequential "stale list" test would NOT have caught it: the second run sees the first's committed delivery and dedupes.

## 3. Notice link pointed at the machine API
The activity-log source used `SourceLink = /api/v2/task/{id}`; a push click navigates the window there (raw JSON).
The SPA already resolves numeric ids (`matchesRef` in `frontend/src/App.tsx`: "an old /board/3/task/464-style link still
resolves"), so `/board/{BoardId}/task/{Id}` is a valid human link without loading the board's PublicId.

## 4. Facts that save the next implementer work
- `frontend/src/sw.ts` already shows ANY push with `{title, body, url}` and opens `url` on click. The implementer listed
  "service worker notice rendering" as left; it is not needed. (The SW also `postMessage`s the payload to open tabs; only
  the approvals inbox listens, keyed on `type`.)
- Contract fields (`sourceLink`, `source`, `workstream`) go into push payloads and later an `href`: validate scheme
  (site path or http(s); reject `javascript:`, `//host`, `/\host`) and lengths (push payloads are capped near 4 KB).
- The activity-log hook writes `RoutingEvent` rows directly (same entity as the API) and the sweep routes them; the first
  source had NO test until this review (a real move into a feedback-kind lane via `/api/items/{id}/move`).
- Feedback-kind lane = "waiting on a human" = the blocker mapping; there is no blocked lane kind.

## Recipe additions to the scratch-instance notes
Same recipe as [[taskmanager-scratch-instance-dev-human-is-non-admin-seed-agent-key-and-users-via-sqlite-4966]] plus:
- Old-schema proof for a new-tables-only PR without a second build: boot once, stop, `drop table` the new tables via
  sqlite3, reboot -> self-heal recreates tables AND indexes. When asserting on `sqlite_master` use `like '%Routing%'`,
  not `'Routing%'` (index names start with `IX_`; my first checker "failed" on that, the product was fine).
- Humans with their own `ApiKeys` row (not agents) let one script check per-recipient inboxes; every unscoped key is
  admin-equivalent, so the 403 check for a non-admin still needs the dev-login cookie human.
- 29 checks in one urllib script, one PID written to a file, ~35 s including the 10 s sweep wait.

## Open questions left on the task (not blockers)
(a) a board with no roles of its own does not inherit its project's roles, so a blocker there reaches nobody;
(b) a blocker also sends FYI to technical owner and informed (the how-to-test says "the owner role only");
(c) web push untested live. All three are in the task comment for the owner.

## Connections
[[taskmanager-review-4966-pr280-responsibility-roles-approved-merged-newtables-selfheal-check-and-scratch-instance-traps]]
(the roles this routes on), [[taskmanager-selfheal-ordering-incident-1434]] (new-tables-only: no ordering hazard, verified),
[[jengowork-agent-testing-lane-gate-blocks-status-put-globally]].

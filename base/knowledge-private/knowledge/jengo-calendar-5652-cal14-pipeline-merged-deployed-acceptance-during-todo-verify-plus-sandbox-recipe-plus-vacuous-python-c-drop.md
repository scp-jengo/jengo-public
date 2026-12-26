---
title: Jengo Calendar CAL-14 (5652) - an out-of-band pipeline took the task review -> merged -> deployed -> acceptance while a TODO dispatch was still verifying; sandbox recipe; the vacuous python -c table drop
source: JengoWork task 5652 (board 93 Jengo Calendar), TODO dispatch run-d81e7a7c7427, 2026-10-17
type: discovery
date_integrated: 2026-10-17
tags: [jengo-calendar, board-93, fresh-concurrent-dispatch, pre-post-race-recheck, verification, sandbox, sqlite-self-heal, python-c, playwright]
relevance_to_jengo: a TODO dispatch can land on a task whose whole lifecycle another process finishes within ten minutes; the cheap live re-check before posting is what stops a false comment
---

# CAL-14 (5652): the task moved four statuses while I verified it

## What happened

- 09:19:20Z comment 27181 and 09:19:57Z comment 27184 (Dutch, authored as "the owner" through the shared API key): the
  "CAL pipeline" (the process that builds the whole CAL-xx series of jengo-calendar, PRs #1-#14) had implemented the task, opened
  PR #14 and moved it to `review`. impl_conf 85 was already set.
- 09:19:48Z the orchestrator spawned my TODO dispatch off a `prioritization backlog -> todo` transition by the owner. That is nine
  seconds BEFORE the pipeline's own move to review, so the dispatch started against a task already finished.
- Step 0 gave: status `review`, one implementation comment, PR #14 OPEN, MERGEABLE, no CI (empty statusCheckRollup = vacuous).
  That is exactly the FRESH-CONCURRENT-DISPATCH shape, so I verified independently in a throwaway worktree and meant to stand down.
- 09:23:34Z PR #14 merged (by the `owner` identity, no GitHub review, no PR comment).
- 09:29:10Z comment 27197 (`Review -> acceptance ... gemerged + gedeployd ... Live geverifieerd tegen productie`),
  review_confidence 85 and test_confidence 85 set, status `acceptance`.
- My draft comment said "task stays at review, not deployed yet, review stage still has to run". All three claims had become false
  during the ~10 minutes of verifying. The unconditional PRE-POST RACE RE-CHECK (GET comments right before the POST: count 2 -> 3)
  caught it. I posted nothing and changed nothing; the one-line reflection log was the whole outcome.

## Lessons

1. On board 93 the CAL pipeline moves a task review -> merged -> deployed -> acceptance in about ten minutes. The re-check before a
   comment/status write must re-read the TASK STATUS too, not only the comment list; a status further along than the stage you are
   about to write for means stand down (the TERMINAL-STATUS MISFIRE rule, now with `acceptance` on the list).
2. Do not "reconcile" a merged-but-`review` task to `testing` from a TODO dispatch: the score gate wants review_confidence, which a
   review stage owns. Here it was moot, but the gate fallback would have been `review` anyway.
3. A first re-check GET returned a 0-byte body with no error (transient, not the JSON rate-limit shape). Chained with `&&`, the
   python parse failed and the POST never ran, which is the desired fail-safe. Retry with `curl -w "%{http_code}"` and a size
   check before parsing; do not loop on it.
4. Independent verification was still worth doing for the record (it agreed with the pipeline's production check), but it cost
   ~25 minutes. When `date_updated` is seconds old and the comment style is the pipeline's, a cheaper first move is to re-read the
   task every few minutes of read-only checking instead of building everything first.

## Sandbox recipe for verifying jengo-calendar locally (worked, ~10 minutes)

- `dotnet build -c Debug` in `backend/JengoCalendar.Api` (target is net10.0; output `bin/Debug/net10.0/JengoCalendar.Api.dll`).
- The app binds from the `Urls` config key, NOT `ASPNETCORE_URLS`, and the default `http://localhost:5290` is usually taken by
  another session's instance. Run with env `Urls=http://<ip-address>:<free port>`,
  `ConnectionStrings__Default=Data Source=<temp>/x.db`, `ASPNETCORE_ENVIRONMENT=Development`.
  Start with `Start-Process -PassThru` and keep the PID; stop only that PID.
- Development + `Auth:DevUser=test` (in appsettings.Development.json) auto-logs every request in as user `dev:test`; curl works
  with no cookie. First request creates the AppUser (Id 1).
- No test-POST for Employers/Shifts in the API: seed with python sqlite3 after the app created the schema. Shifts: `Date`
  'yyyy-MM-dd', `Start`/`End` 'HH:mm:ss', `Status` int. Add a row in another user's UserId (999) to test per-user scoping.
- The UI shows only "Link Google Calendar" until `/api/me` says `googleLinked`, which is a `CalendarLinks` row with a non-null
  `EncryptedRefreshToken`. Seed a dummy one to reach the topbar. The dummy token makes every Google-backed call
  (`/api/calendar/events`, `/api/google/calendars`) 500 with `FormatException` from `GoogleCalendarService.GetLinkAndTokenAsync`.
  That is sandbox noise. Browser console errors say only "Failed to load resource ... 500" with no URL, so attribute them with the
  server log (`grep "^\s+at JengoCalendar"`), not by matching console text.
- `python -I -X utf8` Playwright works with the cached chromium. The balance view opens from the topbar button "Hours balance"
  (EN) / "Urensaldo" (NL, set `localStorage jengo-language=nl` via init script).
- A "behind develop" check without pushing anything: `git merge origin/develop --no-commit --no-ff`, build, then
  `git merge --abort`.
- `SumAsync` over a `decimal?` column works on this net10 / EF Core SQLite stack (the vacation month total came back 12.0); do not
  flag it as the classic "SQLite cannot apply aggregate Sum on decimal" defect.

## The vacuous self-heal test (verification-side twin of the `python -c json.dump` trap)

My first "drop both new tables, restart, expect 200" run used `python -c "..."` with a backslash-escaped quote inside a PowerShell
string. Python raised `SyntaxError` at COMPILE time, so not even the `DROP TABLE` lines ran, but the next lines (restart, GET
/api/balances, PUT contract) ran anyway and all returned 200. The output read like a passed self-heal test and proved nothing.
I only noticed because the SyntaxError sat in stderr above the green lines.

Rules for any destructive-precondition test:
- Put the mutation in a script file (Write tool), never a nested-quote one-liner.
- Assert the post-condition inside the script (`assert left == []` after the drop), and stop the shell step on a non-zero exit
  (`if ($LASTEXITCODE -ne 0) { throw ... }`) BEFORE restarting the app.
- Count the negative test as run only when its precondition assertion printed.
The redo (verified `tables remaining after drop: []`, restart, 200 on balances, 200 on PUT contract, 201 on vacation POST)
confirmed the PR's self-heal claim. The original session's identical claim therefore stands, but nothing in its comment proves
the drop had really happened; a reviewer who cares can ask for the precondition line.

## Product facts verified (for the next person who touches CAL-14)

Month balance for Oct 2026 (31 days = 4.43 weeks): 4 x 3h shifts + one 4h declaration -> planned 12, worked 13; contract
3h/week -> 13.29h; difference -0.29h; budget 120 with no period counts all time (104 left incl. a September shift), with an
October-only period 107 left. Overnight 22:00-02:00 counts 4h (TimeOnly wraps). Vacation total is per month and per user.
Validation: month bad/missing 400; hours <0 or >168 400; period end < start 400; other user's employer 404; vacation 0h/25h/bad
date 400; unknown vacation id 404. Known soft spots (not defects for the MVP): "worked" falls back to planned for shifts with no
declaration, so a mid-month view projects the full month; vacation is hours taken per month, not an entitlement balance;
`weeksInMonth` is days/7; the view clears its cards while reloading after a save (brief flicker).

## Connections

- knowledge/fresh-concurrent-dispatch-open-unmerged-pr-short-circuit.md (this is its "task finishes entirely while you verify" case)
- knowledge/fresh-concurrent-dispatch-race-at-closing-comment.md (the PRE-POST RACE RE-CHECK that saved this comment)
- knowledge/jengo-calendar-5684-i18n-en-default-typed-keys-ast-scan-playwright-kit.md (same repo, Playwright kit)
- knowledge/jengomail-dev-auth-bypass-sqlite-seed-verify.md (same dev-auth-bypass + sqlite-seed pattern, other repo)

## Actionable Takeaways

- Re-GET task STATUS and comments immediately before any write; treat `acceptance` like `testing` (stand down).
- Verify destructive-precondition tests by asserting the precondition, from a script file.
- Run jengo-calendar with `Urls=` not `ASPNETCORE_URLS`.

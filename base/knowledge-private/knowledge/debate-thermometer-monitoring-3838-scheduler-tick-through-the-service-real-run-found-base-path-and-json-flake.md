# Debate Thermometer 3838: monitoring (follow, scheduler tick, history charts, alerts) - a real run found what 117 tests did not

Board 73, `<github-org>/debate-thermometer` (master-only, private; SSH alias + vault PAT). Date 2026-09-24. PR #19, status `review`, implementation_confidence 80, not deployed.

## Design choices worth reusing
- **Scheduler = an HTTP tick into the running service, not a second process.** `POST /monitor/run` (shared `X-Monitor-Token`, endpoint does not exist without the env var) starts one worker thread that calls the same `_run_job(kind="comments")` as a manual re-measure. Jobs, running-job dedup and file writes stay in ONE process, so no cross-process write race on `data/reports`. `monitor.py tick` is a 30-line urllib client for the Windows scheduled task; an overlapping tick gets 409 and the CLI treats that as fine.
- **Cost control lives in the selection, not in the caller**: comments-only, one run per video (shortest follow interval wins), per-run and per-day caps counted from a persisted attempts list (an attempt counts even if the process dies mid-run), exponential back-off per video after failures. `python monitor.py due` shows the queue read-only.
- **Trend = like-for-like**: mean change over videos that were re-measured inside the window only. A new video joining a tag, or old videos that were never re-measured, cannot fake or dilute "from 61 to 74 degrees this month".
- Archived history files never change, so only they are cached (path+mtime+size); current reports are rewritten in place and are always read fresh (a same-size rewrite inside one mtime tick would otherwise serve stale data).

## What only the real run showed
1. **waitress answers at the ROOT of its own port; `BASE_PATH` is only the reverse proxy's prefix** (`SCRIPT_NAME` is overridden by a middleware, `PATH_INFO` is untouched). `/monitor/run` -> 200, `/debat/monitor/run` -> 404, probed with a second server on `BASE_PATH=/debat`. My CLI default URL included BASE_PATH and my unit test asserted that same wrong URL: a test written from the author's assumption confirms the assumption. Probe the real thing.
2. **`analyze_comments` still used bare `parse_json(run_claude(...))`** (only the tags/advice call had `run_claude_json`). The first unattended scheduled re-measure died on the model's unescaped-quote JSON within a minute. Fixed with `run_claude_json` (3 attempts + hint). Any step an unattended job runs needs the retry helper, see [[debate-thermometer-insights-3836-owner-pr-delivered-code-but-live-backfill-crashed-llm-json-flake]].
3. The real run (yt-dlp + 3 Claude calls, ~1 min) on a COPY of the live data (`DEBAT_DATA_DIR`, synthetic history written next to it, port 5391, killed by PID afterwards) proved history +1, translation and `gesprek` kept, back-off reset, alert check executed.

## Other traps
- Task text said "webpush or mail": in-app list + optional SMTP mail is the small option; web push needs VAPID keys + service worker + subscription storage.
- **Sibling PR overlap hides in PR bodies**: `gh pr list --search monitor` found PR #15 (multi-tenant) whose body says "scheduler and alerts stay with monitoring (3838), which can build on `tenants.watchlist()`". Followed per-user here; joining them is task 4043. Read open PR bodies of the same board before designing a shared concept.
- Reduce trial-merge conflicts with the other open PRs: put a new i18n block mid-catalog (everyone else appends at the end), define helpers away from a hunk another PR rewrites (`_run_job` signature), then check with `git merge-tree --write-tree --name-only HEAD pr/N` per PR. Result: only AGENT_PROGRESS.md everywhere, plus app.py/README tail with #15.
- Tests that call code using the real clock (`due_videos()` inside a route, `_run_job` stamping `now`) must anchor their fixture time to `datetime.now()`, not a fixed date.
- Playwright: `inner_text()` returns the CSS-uppercased text of `text-transform: uppercase` headings (compare lower-case); after a click that does fetch + `location.reload()`, `wait_for_load_state()` returns on the OLD page, wait for the expected DOM state instead (`wait_for_function`). Windows print of emoji needs `PYTHONIOENCODING=utf-8`.
- The Bash tool halved backslashes in a quoted heredoc again while patching a script (`replace("\r\n", ...)` became a broken string); use the Write tool, or `chr(13)`. See [[bash-tool-quoted-heredoc-halves-backslashes-use-write-tool]].

## Left for the owner
Set `MONITOR_TOKEN` (service env + env.cmd), restart, register `deploy/run_monitor.cmd` hourly (`schtasks /create /tn DebatMonitor /sc hourly ...`), SMTP_* only for mail. Follow-up 4043: tenant scoping + bridge to `tenants.watchlist()` once #15 and #19 are both merged.

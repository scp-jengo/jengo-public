# Debate Thermometer 3836: owner PR delivered the code, the live backfill had crashed (LLM JSON flake)

Board 73, `<github-org>/debate-thermometer` (master-only, private; SSH alias `user@example.com<github-org>:` + vault PAT as inline `GH_TOKEN`). Date 2026-09-20.

## What happened
- Dispatched 3836 (draagvlak / publicatie-effect / doelgroep + engagement per measurement) at `todo`. The base clone was stale: `git fetch origin` failed ("Repository not found", ambient a client token); the SSH-alias fetch showed master already had PR #10 (`c0d40e1`, message cites `#3836/#3837`) merged 20 minutes earlier and deployed identical to `C:\deployed\debate-thermometer`.
- Code acceptance was met by #10. Operational acceptance ("Backfill gedraaid over alle bestaande metingen") was NOT: `logs/backfill_insights.log` ended in a `JSONDecodeError` on the first of 24 videos and 0/24 reports had `draagvlak`. One failure aborted the whole run (no per-video isolation).
- The parse failure was intermittent: re-running the same prompt on the same video parsed fine. The model now and then emits an unescaped quote inside a long Dutch string.

## Lessons
1. When an owner PR "delivers" a task, judge each acceptance item by RUNTIME evidence, not by code presence: count the data (`glob data/reports/*.json`, how many have the new field), read the tail of the backfill/job log, and look at file mtimes to see whether something ran minutes ago.
2. Any `parse_json(run_claude(...))` on a big structured answer needs a retry helper (`run_claude_json`: 3 attempts, escaping hint appended on retry) plus a shape validator that can also trigger a retry; and a batch script must isolate failures per item (report + exit 1 + resumable "todo = still missing the field" selection). A translation/sync pass over ALL items makes a half-failed earlier run self-repairing.
3. Long LLM batches: add `--shard K/N` and launch N detached processes (`Start-Process cmd /c script.cmd`, log to a task-stamped file). 24 videos (fetch 400 comments + insights + translation) took ~10 min with 4 shards instead of ~1 h serial. Safe because each process writes disjoint per-video files.
4. Proof pattern for "logged-in only, never anonymous/snapshot" on real data: render every live report through the Flask test client against `DEBAT_DATA_DIR=<live data>` as anon/user/admin and grep for the model's own sentences (HTML-escape aware), plus grep the stored snapshot `.html` files and probe the public URL (`/print` must 401).
5. Mutation-check gate tests: delete the `user` condition in the template, watch 3 tests fail, restore. (A mutation that breaks rendering entirely errors instead of leaking, which proves nothing.)

## Tool traps seen this session
- A standalone `sleep N` in Bash is blocked; a bounded `until <check> || [ $SECONDS -ge $end ]; do sleep 10; done` is allowed and waits fine.
- `export GH_TOKEN=...` does not carry to the next Bash call; fetch and use it in the same call.
- Detached PowerShell `Start-Process` jobs outlive the session, so long backfills do not hit the ~600 s headless ceiling.

Related: [[debate-thermometer-translation-3799-owner-moved-to-acceptance-mid-session-llm-json-shape-guard]], [[debate-thermometer-remeasure-3801-duplicate-delivered-by-idless-batch-pr-mid-session]], [[debate-thermometer-admin-advice-3800-idless-batch-delivered-iam-role-claim-name-mismatch]].


## Review round (2026-09-20, REVIEW dispatch): approved and merged PR #11 (3e9a115), status testing

How the implementer's own open uncertainty was closed cheaply, without touching live data:
- "New measurement only tested with mocked LLM": `pipeline.analyze(url, 'nl')` is pure (no storage writes), so a scratch script with `DEBAT_DATA_DIR` set elsewhere and `CLAUDE_EXE=<npm>/claude.cmd` ran a real measurement end to end in ~2 min (real yt-dlp + model): engagement, draagvlak, publicatie_effect, doelgroep and `advies_maker.wat_anders` all came out of the one combined call. The deploy venv (`C:/deployed/debate-thermometer/venv`) has yt_dlp; the system python does not.
- Backfill acceptance: read the 24 canonical `<id>.<lang>.json` files from the deploy folder and assert per video (sections present, `translation.sourceHash == pipeline.source_hash(canonical)`), instead of trusting the job log.
- Visibility: anonymous GETs of `/report/<id>` and `/snapshot.html` in both languages plus `/print`, grepping for the section headings AND the first 40 chars of each generated text (headings alone would miss a template that renders text without heading). Mutation check: drop `and user` from the report.html gate, the anonymous test must fail; restore.
- TaskManager gate: a status PUT to `testing` returned `{"gate":"comment","missing":["comment"]}` (a "comment explaining the move" gate, distinct from the score gate). Post the verdict comment first, then the PUT with scores.

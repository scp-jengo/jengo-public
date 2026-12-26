---
title: `claude -p` keeps every prompt on disk as a session transcript; services that pipe personal data through it need --no-session-persistence
source: task 3841 (Debate Thermometer legal foundation, PR <github-org>/debate-thermometer#17), reproduced 2026-09-23 on the dev server, Claude Code 2.1.280
type: discovery
date_integrated: 2026-09-23
tags: [claude-cli, gdpr, privacy, data-retention, debate-thermometer, youtube-api]
relevance_to_jengo: Any Jengo service that shells out to `claude -p` with user data (comments, mail, documents) silently stores that data in the CLI's config dir; "we do not store X" claims are false until the flag is set.
---

# `claude -p` persists prompts; a "raw data is never stored" claim needs the flag

## The finding
The task said the raw YouTube comments were "only in memory during the analysis". They were not: the Debate Thermometer service calls `claude -p` for every analysis step, and Claude Code writes each session as `<CLAUDE_CONFIG_DIR>/projects/<cwd-slug>/<session-id>.jsonl`, prompt included, also in print mode.

- Reproduced: `echo "... Marker: X" | claude -p --output-format json --model sonnet` -> the JSON result carries `session_id`; the file `projects/<dir>/<session_id>.jsonl` exists and contains the marker (4 hits). With `--no-session-persistence` the same call leaves no file.
- Live impact on 2026-09-23: `C--deployed-debate-thermometer` held 182 `.jsonl` files (32 MB), 34 of them with a `COMMENTS:` block = raw commenter text (files dated 20-21 Sep). Retention is only Claude Code's own `cleanupPeriodDays` (default 30 days, not set in `settings.json`).
- Fix: always pass `--no-session-persistence` (only works with `--print`). Old files have to be deleted by hand.

## Related discoveries from the same task
- `claude -p --output-format json` returns a wrapper `{type:"result", result:<text>, is_error, modelUsage:{"claude-sonnet-5":{...}}, session_id, ...}`. `modelUsage` keys are the exact model ids: the cheap way to record "which model made this" for an AI-transparency statement. Parse defensively (older CLIs print plain text; `--verbose` can give a list).
- YouTube API Services Developer Policies: scraping is prohibited (III.E.6), non-authorised API data (title, channel name) may be kept 30 calendar days without refresh (III.E.4.d) but statistics such as view counts are exempt (III.E.4.b), and a privacy policy that discloses API Services use is required (III.A.2). `captions.download` needs OAuth plus permission to edit the video and costs 200 units, so third-party transcripts have no official route.
- `requests` exception text contains the full URL including `?key=`; a public `/status` endpoint that echoes `str(e)` would leak the API key. Wrap network errors and expose only an i18n key.
- Google bootstrap APIs: with a service account both `serviceusage` and `apikeys` answer 403 "has not been used in project ... or it is disabled" and the YouTube Data API is off in that project; enabling it and minting an API key is a human console step.

## How to apply
1. Before writing "we do not persist X" anywhere (docs, privacy page, DPIA), check the CLI/tooling layer, not only the app's own storage. Test with a marker string and grep the config dir.
2. New `claude -p` call sites that carry user data: add `--no-session-persistence`. Grep other Jengo services for `"-p"` invocations (jengo-agi, coachingplatform, taskmanager) and decide per service.
3. For layered filters (here `privacy.py`), mutation-check every layer: disable one at a time and confirm a test fails.

## Connections
- Related: [[debate-thermometer-pilot-dossier-3844-real-measurement-sales-pdfs-and-subsidy-landscape-2026-09]] (same product, sales side; the pilot dossier should not claim "nothing stored" before PR #17 is deployed and the old transcripts are deleted).
- Dossier: `docs/AVG.md` in <github-org>/debate-thermometer.

# Debate Thermometer 3842: pluggable sources + CSV/JSON import, adopt-and-verify a finished-but-unfinalized session

Task 3842 (board 73), PR #16 (<github-org>/debate-thermometer, base master, not deployed). Date 2026-09-24.

## What shipped
- `sources.py`: `SourceFetcher` / `SourceData` (meta + comments `{id,parent,text,like_count}` + optional transcript), `YouTubeFetcher` (yt-dlp helpers stay in `pipeline.py`, looked up per call so patching `pipeline.fetch_*` still works), `ImportFetcher` (CSV comma/semicolon/tab, UTF-8 or Windows-1252, JSON list/envelope/nested replies, Dutch column aliases, author columns never read, raw upload never stored, content-hash report id so the same export finds the same report).
- `pipeline.analyze()` -> `analyze_source(data)`; prompt wording per platform in `PROMPT_TERMS`, YouTube text pinned byte-for-byte by `tests/golden/youtube_prompts.json`; no `[0 likes]` prefixes when the export has no likes column.
- `meta.source = {platform,url}` (legacy = YouTube), `_platform.html` icon/badge on report, index cards, print; `POST /import` (login + `X-Requested-With: fetch`).

## Lessons
1. **Adopt-and-verify beats redo.** A session had died after committing a full implementation (1472 lines, 86 tests) and opening the draft PR; the task only showed one "Started" comment and status `todo`. Signs it was stale and not live: worktree clean, files untouched ~11 h, nothing running in it. I re-ran the tests, then did what its own tests could not: real runs. A leftover `-trial` worktree with an unfinished merge of another PR is scratch from that session, not work.
2. **Grep for the concept words, not only the platform name.** The test `assertNotIn("youtube", html)` passed while the real full-page screenshot of an import report still had an empty "The conversation - analysis of the transcript / No transcript available for this video" card and "Advice for the video creator". When de-platforming a UI, list the domain words (video, transcript, creator, channel, player, views) in templates + i18n, not just the brand.
3. **Real Claude runs are cheap here (~50 s per import, 3 calls) and worth it**: CSV upload through Playwright + JSON through the API, both NL+EN. Scratch recipe: `DEBAT_DATA_DIR` + `DEV_FAKE_LOGIN=1` + `PORT`, `CLAUDE_EXE=...\npm\claude.cmd`, deploy venv python, start via `Start-Process` and kill the recorded listener PID (`Get-NetTCPConnection -LocalPort`), not the `cmd` wrapper.
4. **Working-copy templates are CRLF (`core.autocrlf=true`, index LF)**: a multi-line `Edit` `old_string` with `\n` matches 0 times on `templates/*.html`/`README.md`/`AGENT_PROGRESS.md`. Do a byte-level replace with `\r\n` (Python, assert count == 1) and keep `git diff --stat` small. JSON i18n files are LF.
5. **Conflict picture without touching worktrees**: `git merge-tree --write-tree --name-only HEAD refs/remotes/pr/N` (git 2.54) per open PR; fetch heads with `+refs/pull/N/head:refs/remotes/pr/N` over the SSH-alias URL. Don't write "conflicts are additive" from memory (I nearly did): #6/#15/#17/#18 all conflict textually with this PR, #19 only in README.
6. Polling a status endpoint in shell: `case "$S" in *'"error"'*)` matches `"error": null`. Parse the JSON.

## Open
Imports appear on the public overview like every measurement (panel says so); per-organisation visibility = multi-tenant PR #15 / task 3843. Reddit/X fetchers not built (task orders own-data first). Not deployed: copy to `C:\deployed\debate-thermometer` + restart after merge.

Related: [[debate-thermometer-ensemble-3840-real-runs-found-dissent-bug-and-first-neutrality-alert-left-8-of-8]] (same adopt-stale-WIP + real-run lessons), [[debate-thermometer-monitoring-3838-scheduler-tick-through-the-service-real-run-found-base-path-and-json-flake]], [[debate-thermometer-topic-tags-3803-implementation-pr-access-llm-dedup-lessons]] (repo access recipe).

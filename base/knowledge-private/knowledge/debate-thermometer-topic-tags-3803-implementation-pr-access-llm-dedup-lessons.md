# Debate Thermometer: topic tags + tag cloud (task 3803, PR #1)

**Date:** 2026-09-20 | **Board:** JengoWork 73 | **Level:** 1-2 (code pattern + repo access mechanics)
Project map lives in `debate-thermometer-og-share-refinement-3795-...md`; this is the implementation side.

## Repo/PR mechanics that cost time
- `<github-org>/debate-thermometer` is private and the ambient `GH_TOKEN` (<ambient-account>) sees "Not Found" on `gh pr list/create` and HTTPS fetch. What worked: **SSH alias for git** (`user@example.com<github-org>:<github-org>/debate-thermometer.git`, `git push <url> <branch>`) and **vault (<ci-account> PAT) as an inline `GH_TOKEN`** for `gh pr create/edit/ready` (PAT has read:org, so `gh pr edit` works, no REST fallback needed). Wrapper pattern: a task-stamped script that fetches the PAT from `vault-api.py credential <project> <id>` at call time, so it never lands in a file or the transcript.
- Trunk-only: base is `master`, no develop, no CI (`statusCheckRollup` empty), so local test runs are the only evidence.
- Working tree is CRLF, the index LF (autocrlf=true). The Edit tool cannot match multi-line strings against CRLF files: `sed -i 's/\r$//'` on the worktree copies first; git then shows no content diff, only stat-dirty `M` entries. Do not stage those (`auth.py` showed ` M` with zero content change).
- The deployed folder `C:\deployed\debate-thermometer` is a plain copy (own `venv` with flask+yt-dlp+waitress, no git, identical to master modulo CRLF). Its `venv\Scripts\python.exe` is the easiest interpreter for tests and Playwright-backed local runs (system Python lacks yt_dlp). `data/` is gitignored, so copying `deployed\data\reports` into the worktree `data/` gives a realistic fixture without touching live.
- Local real-Claude runs need `CLAUDE_EXE=C:\Users\<user>\AppData\Roaming\npm\claude.cmd` (`shutil.which("claude")` finds the extensionless sh shim, which `subprocess` cannot run). Nested `claude -p` works fine from an orchestration session (~5 s per small call).
- yt-dlp on this host is 429-throttled for subtitles and returns almost no comments, so an end-to-end `analyze()` run exercises the wiring but not analysis quality.

## Tag design: what actually mattered
- **Generate tags in one separate call from the finished analyses (topics + camp names of gesprek AND debat), not by extending the two analysis schemas.** Same function then serves new measurements, the backfill (old reports have no raw comments) and re-measurement.
- **"Reuse existing tags" in the prompt over-corrects.** First wording ("only create a new tag if none fits") force-fitted `religie-en-atheisme` onto an Israel video. Adding "do not force it, prefer a new tag" plus "themes that recur in other debates, not phrases specific to this video" fixed it. Verify dedup by reading a full forced backfill, not one report.
- Dedup evidence that is cheap and convincing: run the backfill oldest-first with a growing pool, then (a) compare tag sets of natural sibling videos (two Den Haag demonstration videos shared 6 of 7-8 slugs; a Dutch and an English AI video shared `kunstmatige-intelligentie`) and (b) `difflib` the whole vocabulary for near-duplicates.
- Deterministic safety net behind the LLM: fold plural/singular variants (`-s`, `-en`) onto an *existing* slug only; never strip short slugs.
- **Facet counts:** count tags over the AND-matching subset, always keep selected tags in the cloud with count 0 when nothing matches (stale bookmark stays clickable), and cross-check the rendered counts against a brute-force pass over the raw JSON.
- Query-string hygiene: toggle links must rebuild from `request.args` minus `tags` (keeps `sort` etc. for the sibling sorting task) and the selected set needs a cap, since each unknown slug renders a chip.
- Model replies sometimes carry trailing content after the JSON (1 of 16 calls: `Extra data`). `parse_json` slices first `{` to last `}`, which fails on two objects; fall back to `JSONDecoder().raw_decode` from the first `{`.
- A mid-flight backfill write must be atomic (`os.replace`, with a short retry on Windows `PermissionError` when a reader holds the file) because the live index reads these JSONs continuously.

## Process
- Did not deploy and did not run the backfill on live data before merge: the task text orders it "after deploy", and the tag vocabulary depends on a prompt a reviewer may still change. Left as an explicit post-merge step in the PR and comment.
- Bash heredoc `\\n` collapse (see `bash-heredoc-double-backslash-collapse-invalid-json-1588.md`) bit twice more (pipeline.py, tests): any Python source with backslash escapes goes through the Edit tool, not `python - <<EOF`.

## Related
- [[debate-thermometer-og-share-refinement-3795-https-scheme-webp-thumbnail-two-analyses]] (project map, snapshot = background thread, no request context)
- #3802 sorting (must read `?sort=`), #3801 re-measurement (reuse `pipeline.generate_tags` + `storage.update_report_tags`), #3799 translated tag labels (slug is the key, label is `slug.replace('-', ' ')` until then)

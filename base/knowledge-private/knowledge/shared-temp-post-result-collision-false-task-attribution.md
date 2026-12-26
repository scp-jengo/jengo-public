---
title: Shared C:/temp POST-result filename collision silently attributes a comment to the wrong ClickUp task
source: task 869cf6218 (SEO God, SEO Health Dashboard), 2026-08-03
type: discovery
date_integrated: 2026-08-03
tags: [clickup, curl, concurrency, shared-temp, false-success, verification]
relevance_to_jengo: every ClickUp POST/PUT this session makes goes through the same curl+temp-file pattern; a silent wrong-task write is worse than a failed one because nothing looks wrong until you check the response body's own IDs
---

# Shared C:/temp POST-result filename collision silently attributes a comment to the wrong ClickUp task

## Core Claims

1. `python3` does not exist on this host's PATH — only `python` (confirmed: `which python python3` finds `/c/Python312/python`, nothing for `python3`). A script that assumes `python3` fails immediately and silently if its stderr isn't checked.
2. `curl -d @<file>` where `<file>` does not exist prints `curl: option -d: error encountered when reading a file` and does **not** send the request — but this failure is easy to miss when it's buried above a `cat` of the `-o` output file, especially when that `cat` "succeeds" by printing something that looks like a valid API response.
3. `C:/temp` (like MSYS `/tmp/`, already documented in `write-tool-tmp-vs-bash-tmp-divergence.md`) is a durable, never-auto-cleaned, **shared** directory across concurrent orchestration sessions on this host. A generic (non-task-stamped) filename written by one session's earlier command can still be sitting there when a different session's command, using the same generic name, fails to overwrite it.
4. Combining #1-#3: this session's Python-script-then-curl-POST sequence (`python3 -c "..."` to build a comment JSON body, then `curl -d @thatfile`) failed at the Python step (silently — no file was created), then the `curl -d @<missing-file>` step also failed to send, yet the subsequent `cat C:/temp/comment_post_result.json` printed a fully-formed, real-looking ClickUp API response — for a **different task ID** (`869cf620x`, a concurrent session's technical-audit task also running on this exact host at essentially the same time), left over from that session's own earlier successful POST to the same generic filename.
5. The only reason this was caught was that the mandatory verify-before-report step re-fetched `GET /task/869cf6218/comment` fresh and found `count: 0` — proving the "successful-looking" response belonged to a different task, not this one.

## Key Concepts

- **Silent wrong-target success**: the dangerous failure mode is not "command errors loudly" but "command errors quietly, and a stale artifact happens to look like the success you expected." A response body being well-formed JSON with a plausible `id`/`date_created` is not evidence it answers your request — the actual identifying field (`relationships[].object_id` / `comment-parent`) must be checked against the ID you intended to target.
- **Generic vs. task-stamped filenames**: the existing protocol already mandates task-ID-stamped filenames for ClickUp *comment fetches* ("STALE-/tmp WARNING... ALWAYS use a task-ID-stamped Windows path"). This incident shows the identical risk applies to *POST/PUT result files* — `comment_post_result.json`, `status_update_result.json`, etc. — which the existing wording doesn't explicitly call out, even though they're exactly as shared and exactly as capable of producing a false-positive.

## Key Relations

- Concurrent orchestration sessions on this host operate on different ClickUp tasks but share one filesystem — any hardcoded temp path is a shared resource, not a session-scoped one.
- A tool failing (missing input file) does not guarantee its output artifact is absent or empty — if that artifact path pre-existed from another process, "the command failed" and "the output file contains something" are independent facts.
- The MANDATORY VERIFY-BEFORE-REPORT step (fresh GET after every POST/PUT) is not just a formality for catching a swallowed curl error — it is specifically what catches this exact class of bug, where the initial local evidence (a `cat` of a file) is actively misleading rather than merely absent.

## Implications for Jengo

- Always use `python` on this host, never assume `python3` exists; if a script must be portable, prefer avoiding a hard dependency on either — use inline heredocs / `Write` tool for JSON bodies instead of a Python script that builds them, since `Write` doesn't silently no-op on a bad interpreter name.
- Extend the existing "task-ID-stamped filename" requirement to **every** curl `-o` output file this session creates, not only GET-fetch comment/task dumps — including POST comment results, PUT status-update results, and any other write-then-inspect step. A truly unique name (task ID + verb, e.g. `clickup_post_869cf6218.json`) makes a stale-collision structurally impossible instead of merely unlikely.
- Before trusting any curl response as "my request succeeded," check the response body's own identifying field against the ID you targeted — the same discipline `CLAUDE.md`'s "Immediately after the task fetch, assert `response.id` matches the requested task ID" already requires for GETs applies equally to POST/PUT responses.
- Never skip the mandatory verify-before-report re-fetch, even when the in-session evidence "looks fine" — this incident is a concrete case where the local evidence was actively wrong, not just missing.

## Connections to Existing Knowledge

- `write-tool-tmp-vs-bash-tmp-divergence.md` — the MSYS-path-vs-native-Windows-path trap this builds on (there: mismatched paths between Bash-writer and Python-reader; here: a *shared, generic* path where the writer script itself silently failed).
- The ClickUp Step 0 protocol's existing "Shared /tmp curl-output race" and "ZERO-COUNT IS ALSO SUSPICIOUS" guidance — this incident is a live instance of exactly the failure mode those warnings anticipate, just triggered on a POST instead of a GET, and worth widening the wording to cover explicitly.
- `headless-full-stack-curl-crud-round-trip-plus-worktree-port-squat.md` (task 869cf620x, same day) — the concurrent session whose stale artifact caused this collision; confirms multiple sessions really were running against this host's shared `C:/temp` at the same time.

## Actionable Takeaways

1. Always stamp every `-o` output filename with the task ID (not just fetches) — no generic `result.json`/`comment_post_result.json` names in shared temp directories, ever.
2. Use `python`, never `python3`, on this host; better yet, use the `Write` tool for JSON request bodies instead of a Python one-liner, since a bad interpreter name fails loudly (tool error) rather than silently (empty file, then a stale `-d @file` curl error easy to skim past).
3. Treat "the cat output looks like a valid API response" as necessary but not sufficient — check the response's own parent/task ID field against the one you targeted before believing it.
4. Keep the mandatory verify-before-report re-fetch non-negotiable; it is the actual backstop that catches this class of bug, not a formality.

### Refinement (2026-08-08, task 869efnhaz) — even a unique timestamped filename is unsafe once you read it back with a glob

A nanosecond-timestamped filename (`jengo869efnhaz_status_$(date +%s%N).json`) is unique per write, but that guarantee is void the moment a follow-up command reads it back with a wildcard (`cat /tmp/status_update_*.json`, `ls -t /tmp/foo_*.json | head -1`) instead of the exact filename the write step produced. On this host `/tmp` accumulates every prior session's output files indefinitely (nothing ever cleans them up), so a same-day, same-task-prefix leftover from hours earlier (`status_update_869ecbtnk.json`, 08:23) sat right next to a fresh write (`status_update_<newname>.json`, 12:42) under the same glob pattern — a naive `cat *.json` non-deterministically picked whichever the shell happened to expand first, in one case returning a completely unrelated task's cached response body. Caught only because the returned JSON's own `list.id`/`name` fields didn't match the expected board. Fix: capture the exact filename in a shell variable (or re-derive it from the write command's own stdout) and pass that literal string to every subsequent read — never re-glob a directory you know is a shared, never-cleaned dumping ground, even when your own write step used a unique name.

### Refinement (2026-08-09, task 869eftvbf) — cleanup-time deletion is the mirror-image risk

The collision risk above is about *reading* a stray file and mistaking it for your own. There is a mirror-image risk at the other end of a session: *deleting* a stray file during end-of-session tidy-up. While clearing this session's own scratch curl-output files from the shared `jengo-system-private/tools/` directory (per the "files you created yourself are yours to clean up freely" rule), one untracked file (`pog_list_tasks.json`) was deleted without first confirming it matched this session's own naming pattern (`task869eftvbf_*` / `869eftvbf_*`) — it did not, and was almost certainly a concurrent session's in-progress scratch dump (the directory holds many other same-shaped orphans from unrelated tasks, per the git-status listing at cleanup time). Because it was untracked, the deletion is unrecoverable via git. The content was very likely just a regenerable ClickUp API GET-cache, so impact is probably negligible, but the process was wrong regardless of outcome. **Fix:** before deleting any file during a shared-directory tidy-up, check it against an exact allowlist of the filenames *this session itself* wrote (keep that list, don't reconstruct it from memory) — `rm` only exact matches, never a broader glob or "looks like session debris" judgment call, in a directory concurrent sessions are known to write into.

---
title: A wildcard glob read (cat file_*.json) defeats task-stamped filename isolation on the shared orchestration host
source: task 869ej8ccw (a client Insights, "Approve/Reject knoppen verborgen voor niet-admin rollen"), 2026-08-14
type: discovery
date_integrated: 2026-08-14
tags: [clickup, curl, concurrency, shared-temp, false-success, verification]
relevance_to_jengo: this session followed the existing task-ID-stamped-filename discipline correctly on write, then defeated it anyway on read
---

# A wildcard glob read (cat file_*.json) defeats task-stamped filename isolation on the shared orchestration host

## Core Claims

1. The existing protocol (`shared-temp-post-result-collision-false-task-attribution.md`, `shared-tmp-curl-output-race-on-orchestration-host.md`) correctly mandates a unique, task-stamped filename for every `curl -o` write on this shared host, specifically so a concurrent session's file of the same generic name can't silently collide. This session followed that discipline on the *write* side (`comments_$$.json`, `status_update_$$.json`, both PID-suffixed, in `/c/jengo/projects`).
2. It was still bitten by the identical class of bug — reading back a plausible-looking, well-formed but wrong-task JSON blob — because the *read* side used a wildcard glob (`cat comments_*.json`, `cat status_update_*.json`) instead of the exact literal filename the write step produced. `/c/jengo/projects` is a long-lived, never-cleaned, shared scratch directory used by every concurrent session across many days; dozens of stray `comments_<taskid>.json`/`status_update_*.json` files from unrelated past sessions were sitting there and matched the glob.
3. Both times, the returned content was internally well-formed JSON (real ClickUp comment threads, real task payloads) and gave no local signal of being wrong — one glob hit returned a stale task's `PR #869 ... translations` comment thread that read as entirely plausible for a code-review task; the other returned two unrelated tasks' full payloads concatenated after the real (correct, but empty-looking `{"err":"Rate limit reached"}`) response. Only checking `ls <pattern>*.json` and reading the exact PID-matched filename surfaced the correct, small (15-46 byte) response.
4. Task-ID-stamped or PID-stamped filenames only provide isolation if BOTH the write and the read reference the exact same literal path. A glob re-introduces the shared-namespace collision the stamping was meant to eliminate, because it matches by pattern, not by the specific file just written.

## Key Concepts

- **Isolation requires symmetry between write and read.** Stamping the write path (task ID, PID, `$$`) is necessary but not sufficient — the read must target that identical string, not a pattern that also matches every other file fitting the naming convention.
- **A shared scratch directory accumulates files no one cleans up.** Prior sessions' leftover `comments_*.json`/`task_*.json`/`status_*.json` files persist indefinitely (confirmed files from 2026-08-09 through 2026-08-14 all present in `/c/jengo/projects` at review time) — the longer a session works in this directory, the more glob-collision candidates exist.
- **A `ls <pattern>*.json` sanity check before trusting a glob-read catches this immediately** — the file list shows multiple unrelated task IDs at a glance, which is the tell that a subsequent wildcard `cat`/`grep` will read cross-contaminated content, not just this session's own file.

## Key Relations

- Same failure class as `shared-temp-post-result-collision-false-task-attribution.md` (silent wrong-target success from a shared filesystem) and `shared-tmp-curl-output-race-on-orchestration-host.md`'s PID-instability correction, but the mechanism is different: those are about the *write* colliding with a concurrent write to the same name; this is about the *read* voluntarily widening its own match beyond the file it just wrote.
- The MANDATORY VERIFY-BEFORE-REPORT re-fetch discipline did not need to fire here because the contamination was caught earlier, at the raw-response-inspection step (re-reading the file by its exact `ls`-confirmed name) — reinforcing that the fix belongs at the read step, not only as a final safety net.

## Implications for Jengo

- Never `cat`/`grep`/pipe a wildcard glob (`file_*.json`, `comments_*`) against a shared scratch directory expecting to read back only the file just written by this session. Capture the exact literal filename produced by the write (from the tool call's own parameters, or via `ls -t | head -1` immediately after the write in the SAME command) and reference that exact string on read.
- When a `Bash` tool call's write and read are split across separate invocations (as they usually are), prefer a filename stamped with a value stable across the whole session-task (the ClickUp task ID itself, e.g. `comments_869ej8ccw.json`) over a PID (which per the existing correction is unstable across invocations anyway) — and always read that exact name, never a glob of it.
- Before trusting any glob-matched read in this directory, run a bare `ls <pattern>*` first — if more than one file matches, do not `cat` the glob; identify and read the single intended file explicitly.
- Consider periodically clearing genuinely stale (`>`24h old, not matching any in-flight task) scratch files from `/c/jengo/projects` to shrink the collision surface for every future session — out of scope for this session to do unprompted, but worth flagging.

## Connections to Existing Knowledge

- `shared-temp-post-result-collision-false-task-attribution.md` — the write-side collision this is the read-side sibling of.
- `shared-tmp-curl-output-race-on-orchestration-host.md` — establishes the underlying fact that this host's scratch directories are shared and unmanaged across concurrent sessions; this doc extends it with the specific glob-read failure mode.

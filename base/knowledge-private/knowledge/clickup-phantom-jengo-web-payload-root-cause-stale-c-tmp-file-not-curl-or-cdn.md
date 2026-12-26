---
title: The recurring "phantom jengo-web brain-version-bump payload" on ClickUp fetches was never curl or a CDN - it was a stale C:\tmp\task.json from 2026-07-18 read back through the MSYS /tmp path trap
source: task 869eqp22v (a client Insights backlog refinement), 2026-08-27
type: root-cause-correction
date_integrated: 2026-08-27
tags: [clickup, api, tmp, msys, false-belief, root-cause, orchestration]
relevance_to_jengo: retracts a month-old, 4-sighting false belief ("ClickUp/curl returns another task's content with no error") and replaces it with a boring, fully reproducible file-path bug - the fix is a habit, not a client switch
supersedes: the "durable caching/CDN artifact" and "contamination isolated to the HTTP client" claims in clickup-comment-fetch-returned-wrong-task-content-no-error-signal-869ejhr1k.md
---

# The phantom payload was a file, not the network

## What happened (2026-08-27, task 869eqp22v)

First fetch of the session: `curl ... /task/869eqp22v > /tmp/task.json` followed by
`python -c "json.load(open('/tmp/task.json'))"` printed **task 869dzy8y6** - "jengo-web:
brain/* merge to main -> 3rd version bump + git tag", status `review`, with the exact
`.github/workflows/brain-version-bump.yml` / PR #9 comment that memory and
`clickup-comment-fetch-returned-wrong-task-content-no-error-signal-869ejhr1k.md` call the
"phantom payload" (sightings 2026-07-18 task 869egbvqp, 2026-08-17 task 869ejhr1k,
2026-08-18 task 869ek3x2t). A re-fetch piped straight into python (no file) returned the
correct task. So far identical to the three prior sightings.

## Root cause - proven, not inferred

- `ls -la /c/tmp/task.json /c/tmp/comments.json` -> both exist, both dated **Jul 18 20:40**
  (= the first sighting's date), `task.json` id = `869dzy8y6`, `comments.json` = the
  brain-version-bump PR #9 comment. These are one July session's scratch files.
- `cygpath -w /tmp/task.json` -> `C:\Users\<user>~1.WIN\AppData\Local\Temp\task.json`, dated
  today, id = `869eqp22v` - exactly what curl had just written.
- Native Windows `python.exe` does not consult the MSYS mount table: `open('/tmp/task.json')`
  resolves to literal `C:\tmp\task.json`. So every session that wrote with Bash-native `/tmp/`
  and read with Python got the July file back, byte-identical, every time - which is precisely
  why the "phantom" was always the *same* payload across a month (a real cache artifact would
  have drifted). The 08-18 note that "files written via `-o` silently failed to appear on a
  later `ls` / FileNotFoundError from Python" is the same trap seen from the other side.
- The "PowerShell `Invoke-RestMethod` fixes it" mitigation worked for the wrong reason: it
  never round-tripped through a `/tmp` file at all.

This is `write-tool-tmp-vs-bash-tmp-divergence.md` (6+ documented instances) wearing a
ClickUp costume. The cost of not connecting them: three sessions each concluded "ClickUp API
unreliability mode #3", a memory file told future sessions to distrust curl, and the
orchestration prompt was one step from being hardened against a network failure that does not
exist.

## What changed

- Poison files `C:\tmp\task.json` and `C:\tmp\comments.json` deleted (and the generic
  `%TEMP%\task.json` from this session). Future generic-name reads now fail loudly with
  `FileNotFoundError` instead of returning July's task.
- `skills/clickup-refinement.md` Phase 1: never write an API response to `/tmp/<generic>.json`
  and read it back from Python/Node - pipe curl straight into the consumer, or use an explicit
  `C:/tmp/s<taskid>/...` path for BOTH sides. Phase 4: `rm -f` the payload file before
  rebuilding it and chain build -> recheck -> PUT with `&&` (this same session PUT a stale
  3346-char payload because a failed Python `assert` did not stop a `;`-chained curl).
- `AgentCoordinator.ClickUpApiKeyAccess` (the API-key block every dispatch prompt carries)
  gained the same rule, so the habit is corrected at the point of first fetch.
- Memory `clickup-curl-vs-powershell-cross-task-contamination.md` rewritten to the true cause.

## Generalization

When an "unexplainable" wrong-but-well-formed result is **byte-identical across weeks**, suspect
a stale file on disk before suspecting a cache or the network - caches drift, files don't. The
cheapest diagnostic is `ls -la` on the path each tool *actually* resolves (`cygpath -w` for
Bash, the literal `C:\` form for native binaries) and comparing mtimes.

## Connections

- `write-tool-tmp-vs-bash-tmp-divergence.md` (mechanism)
- `concurrent-agent-tmp-collisions.md` (why generic filenames under a durable dir are poison)
- `clickup-comment-fetch-returned-wrong-task-content-no-error-signal-869ejhr1k.md` (retracted claims; correction section added there)
- `clickup-api-task-id-mismatch-verify-before-act.md` (the `response.id` assertion that caught it today still stands - keep it)

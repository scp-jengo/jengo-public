---
title: A python -c syntax error during body-file construction silently masks a stale file that curl then posts
source: task 750 (jengo-agi, status-change comment gate, TaskManager/JengoWork board 3), 2026-09-01; recurred task 2991 (jengo-cloud-workspace, ChatGPT-app facade PR #76 review fix), 2026-09-20
type: discovery
date_integrated: 2026-09-01
tags: [clickup, jengowork, curl, python, stale-temp-file, verification-gate]
relevance_to_jengo: extends the already-documented "generic-filename request-body hazard" (jengowork prompt, task 869enm4vg) with a new causal mechanism confirmed on a live task — a python -c syntax error, not just a concurrent session, can be the reason a stale file survives to be posted.
---

## Update 2026-09-20 (task 2991) — confirmed recurrence, root cause fixed at the prompt level

Recurred exactly as described below, even with this doc already existing: a `python -c
"...json.dump(...)..."` call embedded an apostrophe (`the owner's`) escaped with the bash
`'\''` trick, which is invalid *inside* a double-quoted `-c` argument — it produced a
`SyntaxError` before `json.dump` ran. The immediately-following `curl -X POST -d
@C:/temp/comment_2991_body.json` was a separate line in the same Bash tool call (no `&&`),
so it ran anyway and posted whatever was already at that path: a stale copy of this exact
task's own earlier "Started: PR #76 (draft)..." comment, left over from hours earlier in
the same session's task history. The stamped-filename mitigation (`comment_2991_body.json`,
not a generic name) did **not** prevent this, because the stale file legitimately belonged
to the same task ID — stamping guards against cross-task/cross-session contamination, not
against a script silently failing to overwrite its own prior output.

Caught only because the very next step (a second, correctly-`Write`-tool-authored attempt)
was posted afterward and a later full comment re-fetch showed 9 comments instead of the
expected 8. Corrected live: `DELETE /comment/{id}` 405'd as expected on JengoWork, so a
short follow-up comment named the duplicate's id and stated the correction — third
confirmed use of that same correction recipe (1113 → 750 → 2991).

Fixed at the source this time, not just re-logged here: `jengo-agi`'s
`AgentCoordinator.cs` (`BuildTodoTaskPrompt`'s STALE-SHARED-TEMP / generic-filename-hazard
section) still *modeled* `python -c "json.dump(...)"` as the way to write a comment body,
right next to the fix recommended below. Updated that prompt text in place to steer toward
the `Write` tool instead, mirroring the earlier COMMENT-POSTING GOTCHA section's own (correct)
guidance a few paragraphs above it. See commit on `<github-org>/jengo-agi` develop,
"improve: agent prompt — warn against python -c for curl comment bodies".

# python -c syntax error masks a stale curl body file

## Core Claims

1. Writing a curl POST body via an inline `python -c "...json.dump(...)..."` script (wrapped
   in bash double quotes) is fragile — the python snippet can throw a `SyntaxError` and abort
   before `json.dump` ever runs, with the shell command exiting non-zero.
2. If the immediately-following `curl -d @<path>` step is written as a *separate* command (or
   the exit code isn't checked), curl still runs and posts whatever bytes are CURRENTLY on disk
   at that path — silently succeeding with the wrong content instead of failing loudly.
3. This is deceptive in a NEW way beyond the already-documented generic-filename hazard: the
   file that "wins" isn't necessarily from a different concurrent session's task — it can be a
   stale leftover from an EARLIER ROUND OF THE SAME TASK, so the posted content is topically
   plausible (a real past comment on this exact task) rather than obviously wrong. A quick
   sanity skim of the posted text can look legitimate at a glance.

## Key Concepts

- **Silent script failure, silent shell continuation:** two independent `curl` calls chained
  by newlines (not `&&`) in one Bash tool invocation each run regardless of the previous
  command's exit code. A python `SyntaxError` on the write step does not stop the read/POST
  step that follows.
- **Same-task stale content:** on task 750 this manifested as re-posting comment 3572's exact
  text ("Started: draft PR https://github.com/<github-org>/jengo-agi/pull/135") as a NEW comment
  during a later review-fix round, because `C:/temp/comment_750_body.json` still held that
  round's body from when the draft PR was first opened.

## Architecture / Mechanism

The write attempt used `python -c "..."` with the dict literal and the multi-line comment text
both embedded inside the same double-quoted bash argument. Something in that string (embedded
quotes/parens interacting with bash's own quoting) produced a python tokenizer error
(`SyntaxError: closing parenthesis ')' does not match opening parenthesis '{'`) — the exact
byte-level cause wasn't pinned down, but the fragility itself is the actionable finding, not
the specific character. The follow-up `curl -d @C:/temp/comment_750_body.json` command ran
unconditionally in the next line and posted the stale file, producing a well-formed 200 OK
with a real `id`/`date` — indistinguishable from success by the existing "check the response's
identifying field" gate, since that gate only proves the right TASK was hit, never the right
CONTENT (this is the same limitation already named in the JengoWork prompt's own
generic-filename-hazard section).

## Key Relations

- The existing protocol step ("immediately before the `curl -d @<file>` call, read the file
  back and print/check its content") is what actually caught this — it worked as designed.
  The gap isn't in that check; it's in HOW the file gets written in the first place.
- Using the `Write` tool (not `python -c` inline scripting) to create the body JSON file
  sidesteps this failure class entirely: `Write` either succeeds and the file has the exact
  intended content, or the tool call itself errors — there's no silent partial-failure state
  where an old file is left untouched and later trusted.

## Implications for Jengo

- **Prefer the `Write` tool over `python -c "...json.dump..."` for constructing any curl
  POST/PUT body**, especially for ClickUp/JengoWork comment/status payloads. This also
  sidesteps the already-documented UTF-8/typographic-punctuation mangling bug for the same
  call shape (`taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43.md`)
  since `Write` never round-trips the string through bash argv at all.
- If `python -c` must be used for some reason, chain the write and the verification/post with
  `&&`, not separate newline-delimited commands, so a script failure actually stops the POST.
- When a wrong-content comment is found live (as here), the existing correction protocol
  (`DELETE` first — expect 405 on JengoWork, comment deletion isn't supported there — then a
  short plain-language follow-up comment naming the wrong comment's id) is confirmed to work
  end-to-end; this session is a second live confirmation after task 1113.

## Actionable Takeaways

- Default to `Write` for any curl request-body JSON file from now on, not just when the string
  contains non-ASCII typography.
- Keep verifying file content immediately before the POST regardless — this catches failures
  from `Write` misuse too (e.g. writing to the wrong path), not just `python -c` fragility.

## Connections to Existing Knowledge

- `clickup-comment-cross-task-contamination-plus-unlanded-status-put.md` — same root failure
  class (stale/wrong content posted with a well-formed success response), different concurrency
  mechanism (cross-task contamination there, single-task stale-round-file here).
- `taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43.md` — same call
  shape (inline curl comment POST), different bug (UTF-8 mangling vs. stale-file masking).

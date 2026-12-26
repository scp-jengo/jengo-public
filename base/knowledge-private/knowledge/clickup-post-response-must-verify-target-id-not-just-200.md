---
title: A ClickUp POST that looks like a 200 success can be a stale leftover file for a different task
source: watchdog session, task 869ebn59q (a client Insights, payment flow for report/dossier downloads), 2026-07-31
type: pattern
date_integrated: 2026-07-31
tags: [clickup, curl, tmp-race, verification, orchestration-host]
relevance_to_jengo: extends the existing shared-tmp curl race pattern with a near-miss that could silently misattribute a posted comment
---

# ClickUp POST response must be checked against the intended task ID, not just parsed as JSON

## Core Claim

A `curl -X POST .../comment --data-binary @file.json -o result.json; cat result.json` sequence
can print a perfectly well-formed, genuine ClickUp API success response — real comment ID, real
`date_created`, no error field — for a **completely different task** than the one just posted to,
with zero indication anything went wrong, if two things line up: (1) the actual POST silently
never happened (e.g. curl's own `--data-binary @file.json` failed because `file.json` doesn't
exist, so curl exits with an error and never sends the request or touches `-o`), and (2) a stale
`result.json` from an earlier, unrelated command — possibly a different concurrent orchestration
session's — already sits at that exact path.

## What Happened

Posting the watchdog diagnosis comment on task 869ebn59q used this shape:
```
python3 - <<'PYEOF'
... write comment_body.json ...
PYEOF
curl -X POST .../task/869ebn59q/comment --data-binary @comment_body.json -o comment_post_result.json
cat comment_post_result.json
```
`python3` doesn't exist on this box (only `python` does — already documented in
jengo-system-private/CLAUDE.md's Python section) so the heredoc silently failed with exit 127 and
`comment_body.json` was never written. curl then printed `curl: option --data-binary: error
encountered when reading a file` (correct — the file genuinely didn't exist) and, having failed
before ever sending the request, did **not** write to `-o comment_post_result.json`. But `cat
comment_post_result.json` still produced a full, valid-looking ClickUp comment-creation response —
because a file with that exact generic name already existed at that path from an earlier, unrelated
action (most likely a concurrent orchestration session's own identically-named scratch file — this
host runs several sessions in parallel against the same shared cwd/temp locations, see
[[shared-tmp-curl-output-race-on-orchestration-host]]). The embedded `relationships` array named
`comment-parent: task 869dpf0wr` — a different task entirely — which is the only tell that
anything was wrong; the top-level shape of the response gave no hint by itself.

## Why It Matters to Jengo

The existing shared-tmp race pattern already establishes "don't trust a generic path under a
shared directory for read-back." This occurrence adds two things that pattern didn't cover:
1. The collision isn't limited to **output** files read back later — it happened on an **input**
   file (`--data-binary @file`) that curl needed to *send*, and the visible symptom was curl's own
   error message, which reads as "the command failed, nothing happened" — exactly the false
   assumption that let a stale success response go unnoticed on the very next line.
2. A command that partially fails (the data file didn't exist) can still leave a fully-formed,
   syntactically perfect "success" artifact sitting one `cat` away, purely because a sibling
   process wrote there first. HTTP-status-shaped correctness (valid JSON, an `id` field, no `err`
   key) is not evidence the request you just issued is the one that produced it.

## Implications for Jengo

- Never trust a POST/PUT response's mere well-formedness as proof of success. Check the field
  that names *what it operated on* (`relationships[].object_id` / `object_type: task` for
  ClickUp comments, or the equivalent identifying field for any other API) against the task/entity
  ID you intended to hit, every time — not just when something already looks suspicious.
- Treat curl's own stated failure ("error encountered when reading a file", "couldn't open file")
  as a hard stop: do not proceed to inspect `-o` output as if the call ran. Re-diagnose why the
  input file is missing (wrong command name like `python3` vs `python`, wrong cwd, prior step
  silently failed) before retrying.
- Extend the existing fix from [[shared-tmp-curl-output-race-on-orchestration-host]] (namespace
  scratch filenames by task/PR ID) to **every** scratch file in a shared cwd, not just ones under
  `/tmp` — this occurrence used a plain relative filename in the session's primary working
  directory, which is exactly as shared across concurrent sessions on this host as `/tmp` is.

## Connections to Existing Knowledge

- [[shared-tmp-curl-output-race-on-orchestration-host]] — the parent pattern; this is a variant
  (input-file collision + failed-command masking, rather than output-file read-back racing).
- [[jengoagi-orchestrator-requeues-already-shipped-tasks]] — same underlying cause (many
  concurrent sessions sharing one host's filesystem) surfacing in a different subsystem.

## Actionable Takeaways

- Always namespace scratch filenames with the task ID (or PR number), even for quick one-off
  `curl -o`/`--data-binary @` files in the session's own cwd — "cwd-relative" is not "private."
- After any ClickUp (or other API) write call, read back the specific identifying field in the
  response and assert it equals the intended target before considering the action done.
- If a shell command emits its own error text, do not read output artifacts from a later command
  in the same pipeline as if the failing command's effects still landed.

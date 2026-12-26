---
title: JengoWork PUT /task/{id} (description field) silently mojibake-corrupts non-ASCII UTF-8 — the file+--data-binary workaround does NOT prevent it
source: JengoWork task 397 refinement (Coaching Platform board, coachingplatform repo)
type: discovery
date_integrated: 2026-08-16
tags: [taskmanager, jengowork, clickup-compat, curl, utf-8, mojibake, windows, refinement]
relevance_to_jengo: Extends taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43.md with a DIFFERENT, more dangerous failure mode on a DIFFERENT endpoint.
---

# JengoWork `PUT /task/{id}` description field silently corrupts non-ASCII UTF-8

## Core Claims

1. `PUT /api/v2/task/{id}` with a `description` field containing a typographic em-dash
   (U+2014, "—") does **not** fail like the known comment-POST bug — it returns HTTP 200 and
   the em-dash comes back from the server re-encoded as mojibake (`â€"`, the classic
   UTF-8-bytes-misread-as-Windows-1252-then-re-encoded pattern). The stored task description is
   now permanently corrupted at that byte range unless overwritten again.
2. This is a **different, more dangerous class of failure** than the already-documented
   comment-POST bug (`taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43.md`):
   that one fails LOUDLY with an HTTP 400 and a misleading-but-visible error, so nothing bad
   gets stored. This one fails SILENTLY with an HTTP 200 — the request "succeeds" and bad data
   goes into the database with no signal anything went wrong, unless you specifically re-fetch
   and eyeball/grep the result afterward.
3. Critically, **the documented fix for the comment-POST bug does NOT fix this one.** The
   comment-POST doc's fix is "write the body to a file with the Write tool, POST with
   `curl --data-binary @file`, bypassing shell argv encoding entirely." On this task I did
   exactly that for the description PUT — verified via raw byte inspection (`open(path, 'rb')`)
   that both the source `.txt` file and the JSON payload file sent to curl contained the
   *correct* UTF-8 bytes for the em-dash (`\xe2\x80\x94`) before the request — and the server
   still returned corrupted mojibake in its response body. This means the corruption is not a
   client-side Bash-tool/MSYS argv-encoding artifact (the root cause of the comment-POST bug) —
   it happens server-side, in how this specific endpoint/field decodes or round-trips the
   request body. The `--data-binary @file` technique is not a universal fix for this API; it
   only fixes the specific argv-mangling mechanism the comment endpoint suffers from.
4. Root cause was NOT isolated further this session (no time spent testing whether an explicit
   `Content-Type: application/json; charset=utf-8` header, or a different HTTP client, avoids
   it — the first PUT used a bare `Content-Type: application/json` and corrupted; the follow-up
   test that used `charset=utf-8` contained zero non-ASCII bytes, so it proves nothing either
   way). Treat the charset-header question as open, not resolved.

## The fix used on this task

Stripped all em-dashes from the description text (replaced with plain ASCII ` - `) and
re-PUT — the corruption cleared on the next GET. **General guidance: avoid ALL non-ASCII
typographic punctuation (em-dash, en-dash, curly quotes) in any JengoWork task `description` or
`name` PUT, not just in comment bodies** — plain ASCII substitutes (`-` for `—`/`–`, straight
quotes `"`/`'` for curly ones) are safe and indistinguishable in practice for these plain-text
fields.

## How this was caught

Not caught by an error — the PUT returned 200 and looked fine on the terminal's own UTF-8
rendering of the JSON response initially. It was caught by deliberately re-reading the raw JSON
response with `json.load()` and eyeballing the actual `â€”` escape sequence in
the field (three separate `\uXXXX` escapes where one `—` should be) — a strong tell for
this exact mojibake pattern. **Any session that writes non-ASCII content to a JengoWork task
field should re-fetch and check for `â€` / stray multi-codepoint escape runs in the response
before trusting the write succeeded cleanly**, the same discipline the harness already applies
to task-ID mismatches (`clickup-api-task-id-mismatch-verify-before-act.md`).

## Connections to Existing Knowledge

- `taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43.md` — the sibling
  bug on `POST /task/{id}/comment`; same symptom family (UTF-8 mojibake), different root cause
  (client-side argv mangling there, apparently server-side here), different failure visibility
  (loud 400 there, silent 200 here).
- `refinement-artifacts-on-open-predecessor-pr.md` — unrelated bug, but this same session also
  hit that pattern class (see the sibling knowledge entry on this task's actual refinement
  content, JengoWork board 8 / `<github-org>/coachingplatform` repo mapping).

## Actionable Takeaways

- Default to ASCII-only punctuation in every JengoWork `description`/`name` PUT body, not just
  comment POSTs — the file+`--data-binary` workaround that fixes comments does not fix this.
- After any JengoWork write containing non-ASCII characters, re-GET and check the raw response
  for mojibake before considering the write verified.
- `AgentCoordinator.cs`'s `BuildJengoWorkApiNote()` COMMENT-POSTING GOTCHA block has been
  extended (this session) to name the description-PUT case explicitly, since the existing text
  only warned about comment bodies — a refinement agent drafting a description has no reason to
  read a "COMMENT-POSTING" labeled warning as applying to its own write. See
  `jengo-knowledge-private/logs/harness-evolution.log.md`, 2026-08-16 entry.

---
title: TaskManager/JengoWork comment POST — inline `curl -d` mangles non-ASCII UTF-8, producing a misleading model-binding error
source: JengoWork task 43 review (taskmanager repo, BatchReview completion message)
type: discovery
date_integrated: 2026-08-09
tags: [taskmanager, jengowork, clickup-compat, curl, utf-8, windows, git-bash, comments]
relevance_to_jengo: Extends taskmanager-apikey-lifecycle-and-clickup-v2-comments-869efqmhk.md (which verified the comment endpoint's happy path) with a failure mode that produces a confusing, API-side-looking error for what is actually a client-side shell encoding bug.
---

# TaskManager/JengoWork comment POST — inline `curl -d` mangles non-ASCII UTF-8

## Core Claims

1. `POST /api/v2/task/{id}/comment` with `comment_text` containing a typographic em-dash
   (U+2014, "—") passed **inline** via `curl -d '{"comment_text":"... — ..."}'` in this Bash
   tool's git-bash/MSYS environment on this Windows host fails with a 400 whose error message
   looks like a totally unrelated schema problem: `{"errors":{"req":["The req field is
   required."],"$.comment_text":["The JSON value could not be converted to
   TaskManager.Api.Controllers.ClickUpV2Controller+V2Comment. ..."]}`. There is no `req` field
   anywhere in the actual request or the `V2Comment(string Comment_text)` record — that error
   text is a red herring produced by ASP.NET's JSON binder choking on malformed bytes, not a
   real validation failure.
2. Isolated by a 3-way controlled test against the same live endpoint: a plain ASCII hyphen
   succeeded (`"test A - plain hyphen inline"` → 200), an inline em-dash failed
   (`"test B — em dash inline"` → 400 as above), and backticks + literal `\n\n` escape
   sequences with NO em-dash succeeded (`"test C \`backtick\` line1\n\nline2"` → 200). This
   rules out backticks/multiline-escapes as the cause (an earlier hypothesis) — the em-dash
   itself is what breaks it.
3. The fix is not "always use `--data-binary @file`" (though that also works, since a file
   written via the Write tool is correctly UTF-8 encoded and curl reads its bytes directly,
   bypassing shell argv processing) — the narrower, cheaper fix is simply: avoid typographic
   punctuation (em-dashes, en-dashes, curly quotes) in any `curl -d '...'` inline payload on
   this host; use a plain ASCII hyphen `-` instead. This is a client-side (Bash tool/MSYS
   argv-encoding) issue, not a limitation of the TaskManager API itself.

## Implications for Jengo

- When composing a ClickUp/JengoWork comment body to post via inline `curl -d`, prefer plain
  ASCII punctuation (`-` not `—`) — this is simplest and avoids the whole class of failure.
- If a comment body must contain non-ASCII characters (accented names, real em-dashes for
  house style, etc.), write it to a file with the Write tool first and post via
  `curl --data-binary @path/to/file.json` instead of inline `-d`.
- If a `curl -d` POST to this endpoint (or likely any ASP.NET JSON-body endpoint reached via
  this Bash tool on this host) returns a `req field is required` error that doesn't match the
  actual request shape at all, suspect UTF-8 mangling in the inline payload before suspecting
  the API schema — re-test with the exact same content stripped of any non-ASCII character.
- **Process lesson, not just a technical one:** this was discovered by testing payload variants
  directly against the live task under review (task 43) rather than a scratch task, leaving 2
  harmless-but-noisy test comments ("test A...", "test C...") permanently on that task's thread
  — there is no comment-delete endpoint in this API to clean them up afterward. Future sessions
  debugging a comment-POST failure should isolate the cause against a disposable/scratch task
  id, not the task actually being worked.

## Connections to Existing Knowledge

- `taskmanager-apikey-lifecycle-and-clickup-v2-comments-869efqmhk.md` — verified the same
  endpoint's happy path; this doc adds the failure mode that happy-path check didn't exercise.
- `write-tool-tmp-vs-bash-tmp-divergence.md` — a different but related class of
  Windows/git-bash-vs-native-tool path/encoding mismatch on this same machine.
- General pattern already known ("post ClickUp via Python urllib, not curl -d @file — Windows
  path mismatch") is about a *different* failure (path resolution for `@file` on Windows); this
  is specifically about inline `-d` payload byte-mangling, a distinct root cause worth not
  conflating with that one.

## Actionable Takeaways

- Default to ASCII-only punctuation in inline `curl -d` JSON payloads against this API on this
  host; reserve `--data-binary @file` (Write-tool-authored file) for any body needing real
  Unicode typography.

## Confirmed Occurrence #2 (2026-08-10, task 359)

Reproduced identically: a review-verdict comment for JengoWork task 359 (taskmanager swimlane
templates) containing one inline em-dash in `curl -d '{"comment_text":"...— ..."}'` failed with
the exact same misleading `"req field is required"` / `V2Comment` conversion error. Fixed the
same way — wrote the body to a scratch JSON file with the Write tool and posted with
`curl --data-binary @path`, which succeeded on the first try. No new information; this entry
exists only to raise confidence from n=1 to n=2 and confirm the fix generalizes across
sessions/tasks without re-derivation. Cleaned up the scratch file after posting.

## Confirmed Occurrence #3 (2026-08-12, task 365, jengo-agi repo)

Third occurrence, first one outside the taskmanager repo itself — a merge-confirmation comment
for JengoWork task 365 (jengo-agi, board 1) containing an inline em-dash and a curly-quote-free
but em-dash-bearing sentence failed with the identical `"req field is required"` / `V2Comment`
error on the first attempt. Same fix, same result: rewrote the body with plain ASCII hyphens and
posted via `curl --data-binary @path/to/file.json` (a Write-tool-authored scratch file), which
succeeded immediately. This confirms the failure is tied to the Bash-tool/MSYS inline-argv path
specifically, not to any one task board or repo. Given three independent occurrences across two
different boards, `AgentCoordinator.cs`'s `BuildJengoWorkApiNote()` now inlines this warning
directly into the JengoWork routing-override preamble every JengoWork-routed prompt receives
(same treatment already given to the `testing`-status gate finding in the sibling doc) — see
`jengo-knowledge-private/logs/harness-evolution.log.md`, 2026-08-12 entry.

## Confirmed Occurrence #4 (2026-08-22, task 869enmcz1, jengo-agi/GitHub PR comment) — new trigger mechanism, worse failure mode

Same failure class, a genuinely new trigger and a worse outcome: this time the target was a
**GitHub** PR comment (`gh api repos/.../issues/104/comments -f body="$(python -c "...")"`),
not a ClickUp/TaskManager comment, and the payload was never passed as a raw inline `-d '...'`
string at all — it was generated by a `python -c "..."` one-liner (double-quoted at the bash
level) whose own triple-single-quoted Python string contained real em-dashes AND a stray
`'\''` (the classic bash single-quote-escape idiom), then captured via `$(...)` command
substitution and handed to `gh api -f body=`. The `'\''` idiom is meaningless inside a
double-quoted bash argument and inside a Python string — bash passed it through as four literal
characters, which is why the final posted GitHub comment showed `index.html'''s own` instead of
`index.html's own`. Separately, every em-dash in the same payload came out as the literal control
sequence `^W` (ASCII 0x17, ETB — not a display/pipe mojibake artifact this time, an actual
corrupted byte accepted and stored by GitHub's API). **Unlike occurrences #1-3, this did NOT
fail loudly** — `gh api` returned 200 with a well-formed comment object, so the corruption was
only caught by manually reading the API response body back before moving on, not by an error
message. Root cause: nesting a `python -c "..."` string generator inside a `$(...)` command
substitution that itself feeds a `-f`/`-d` flag adds a THIRD quoting layer (Python string
literal → outer bash double-quotes → command substitution reinsertion) on top of the two the
existing occurrences already cover — mixing single-quote-escape idioms across layers, or hitting
any quoting-layer edge case, silently corrupts the substituted text instead of erroring. Fixed
the same way as occurrences #1-3, but this generalizes the fix beyond "avoid inline curl -d":
**never generate a comment/PR body via a `python -c` (or any inline-shell) string builder nested
inside a command substitution — always Write the JSON body to a file with the Write tool
directly (no python string-escaping involved at all), read it back once to confirm the exact
content before posting (`python -c "print(json.load(open(path))['field'][:100])"`), then post
with `curl --data-binary @path` or `gh api ... --input path`.** The corrupted GitHub comment was
caught, deleted (`gh api -X DELETE repos/.../issues/comments/<id>`), and reposted clean from a
Write-tool-authored file. This is the first occurrence where the corruption was silent
(200 OK, no error) rather than a loud 400 — treat ANY inline-shell-generated non-ASCII payload
as unverified until you've read the actual posted content back, not just the HTTP status code.

## Actionable Takeaway (updated after occurrence #4)

The narrow "avoid em-dashes in inline `curl -d`" fix from occurrences #1-3 is necessary but not
sufficient — it doesn't cover a `python -c` generator nested inside `$(...)`, which can corrupt
silently (200 OK) instead of failing loudly. The robust fix, going forward: for ANY comment/PR
body containing non-ASCII punctuation (em-dashes, curly quotes, accented names) on this host,
skip inline shell/Python string-building entirely — use the Write tool to author the JSON body
file directly, verify its content with a read-back before posting, and post via
`--data-binary @file` / `--input file`. Reserve inline `-d`/`-f` only for pure-ASCII payloads.

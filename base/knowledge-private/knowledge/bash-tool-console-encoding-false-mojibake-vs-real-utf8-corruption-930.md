---
title: A "�" in Bash-tool output can be a Windows console rendering artifact, not real UTF-8 corruption — verify against raw bytes/JSON escapes before diagnosing a mojibake bug
source: JengoWork task 930 (a client project-theme), PR #6
type: gotcha
date_integrated: 2026-08-29
tags: [encoding, utf-8, mojibake, windows, bash-tool, wordpress, wp-rest-api, false-positive]
relevance_to_jengo: general — applies to any Bash-tool session on this Windows host that pipes non-ASCII text (curl output, file reads) through `python -c "..." ` or prints it directly to the transcript, not just a client project.com or WordPress REST work
---

# A "�" glyph in Bash-tool output is not proof of real data corruption

## Core Claims

1. When a Python one-liner reads UTF-8 bytes from stdin/a file and prints a string containing
   a non-ASCII character (e.g. an en dash `–`, U+2013) on this Windows host inside the Bash
   tool, the character can render as the Unicode replacement glyph `�` in the tool's captured
   output — purely a terminal/console-codepage rendering limitation, not evidence the
   underlying bytes are wrong.
2. This looks identical, at a glance, to a REAL corruption bug already documented elsewhere in
   this environment's own prompt scaffolding — the JengoWork "DESCRIPTION-PUT GOTCHA" (a
   `PUT /task/{id}` endpoint that silently mojibake-corrupts stored text server-side, with no
   error to catch it). Seeing `�` after writing/creating content is exactly the shape of symptom
   that gotcha primes you to expect, which makes the console-rendering explanation easy to miss
   and a "fix" easy to over-apply where none is needed.
3. The distinguishing test is cheap and conclusive: re-fetch the SAME content as raw bytes (not
   through a `print()`/decode step whose output goes through the console) and check either (a)
   the raw UTF-8 byte sequence directly (`data.find(b'...')`, inspect the hex — `\xe2\x80\x93` is
   a correct en dash) or (b) if the transport is JSON, the `\uXXXX` escape WordPress's REST API
   emits for non-ASCII characters in its raw response body (`–` in the file bytes, before
   any JSON decode) — both are unambiguous and bypass the console entirely.

## Key Concepts

- **Three independent layers, only one of which was actually broken elsewhere in this repo
  family**: source bytes (correct) → wire transport/storage (correct here) → local terminal
  rendering (lossy, expected, harmless). The JengoWork gotcha this doc contrasts with is a
  layer-2 bug (storage-level corruption); what happened in task 930 was purely layer-3.
- A `python -c "print(x)"` call inside this Bash tool inherits Windows' console codepage for
  stdout, which is not guaranteed to be UTF-8 — `sys.stdout` can silently replace unencodable
  characters with `�` on write, with the underlying Python string (and any file written from it
  via `encoding='utf-8'`) staying fully correct.

## Architecture / Mechanism

Task 930 created a WordPress page via the REST API with Dutch content containing several en
dashes. A `curl ... | python -c "json.load(sys.stdin); print(...)"` check of the live page
showed `�` in place of every en dash, which visually matches the JengoWork DESCRIPTION-PUT
mojibake gotcha closely enough to prompt a "the data got corrupted server-side" hypothesis.
Verification instead of assumption:
```python
data = open('page.html', 'rb').read()          # raw bytes, no decode
idx = data.find('gebruiken'.encode('utf-8'))
print(data[idx-5:idx+60])                       # b'...\xe2\x80\x93...'  <- correct UTF-8
```
`\xe2\x80\x93` is exactly U+2013 in UTF-8 — the data was correct the whole time; only the
earlier `print()` call's console rendering was lossy. The same check also works one layer
earlier, directly on a raw (undecoded) `curl -o file` response body: WordPress's REST API emits
`–` as a plain JSON escape sequence for the same character, visible with a raw
`grep`/`bytes.find` before any JSON parsing touches it.

## Implications for Jengo

- Before concluding any WP-REST-created (or other API-created) content is corrupted because a
  `�` appeared in a Bash-tool transcript, re-check via raw bytes or the wire-format escape
  sequence, not via another `print()`/console round-trip — a second print will show the same
  false artifact and can look like "confirmation" of a bug that isn't there.
- This is the mirror-image false-positive of the JengoWork DESCRIPTION-PUT GOTCHA already in
  this environment's prompt scaffolding: that one is real (server-side, JengoWork's own PUT
  endpoint) and needs the ASCII-punctuation workaround; this one is fake (this Windows host's
  console) and needs no code change at all — don't apply that gotcha's fix reflexively to every
  future `�` sighting without first checking which layer actually produced it.

## Connections to Existing Knowledge

- Contrast case: the JengoWork task-manager's own DESCRIPTION-PUT GOTCHA (real, server-side,
  documented in this session's injected prompt context, `jengowork-task-put-description-utf8-mojibake-task397.md`)
  — same visual symptom, different (and non-overlapping) root cause and fix.

## Actionable Takeaways

- On seeing `�` in any Bash-tool output derived from non-ASCII content, before touching any
  code or re-uploading anything: dump the same content as raw bytes (`open(path, 'rb').read()`)
  and either eyeball the UTF-8 hex sequence or grep for the wire-format `\uXXXX` escape. Only
  treat it as a real corruption bug if that raw-byte check also shows something other than the
  correct UTF-8 sequence.

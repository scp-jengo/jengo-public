---
title: curl | python -m json.tool pipe can mojibake-mangle UTF-8 for display only — verify raw bytes before flagging an encoding bug
source: JengoWork task 546 (taskmanager, PR #7, Analytics dashboard review), 2026-08-19
type: pattern
date_integrated: 2026-08-19
tags: [verification, curl, utf-8, mojibake, false-positive, review]
relevance_to_jengo: prevents a false CHANGES REQUESTED finding during live-verification of a review
---

# curl | python -m json.tool pipe can mojibake-mangle UTF-8 for display only

## Core Claims

1. In this host's Bash tool (git-bash/MSYS), piping `curl`'s stdout directly into
   `python -m json.tool` can visually mangle non-ASCII UTF-8 characters into mojibake
   (classic UTF-8-bytes-read-as-Windows-1252 corruption) purely as a display artifact —
   the actual HTTP response bytes on the wire are correct UTF-8 the whole time.
2. Concretely: a JSON field containing "→" (U+2192, UTF-8 bytes `E2 86 92`) displayed via
   `curl ... | python -m json.tool` came out as `â†’` — three separate escape
   codes, each matching the Windows-1252 interpretation of one of those three UTF-8 bytes
   (`E2`→â, `86`→†, `92`→’). A correctly-round-tripped arrow would print as a single
   `→` escape, not three.
3. This is a sibling gotcha to the already-documented "COMMENT-POSTING GOTCHA" (inline
   `curl -d` argv UTF-8 mangling on write) — same root cause class (MSYS/Bash-tool pipe
   encoding), but on the READ side instead of the write side.
4. Ground truth check: write curl's output to a file with `-o`, then read the raw bytes in
   Python (`open(path, 'rb').read()`) and hex-dump the relevant slice. If the raw bytes are
   the correct UTF-8 encoding of the expected character, the corruption is 100% a display/pipe
   artifact of this session's tooling, not a bug in the server or the code under review.

## Key Concepts

- **Mojibake**: text corruption from decoding bytes with the wrong character encoding.
  Windows-1252-reading-UTF-8-bytes produces the specific 2-3-character-per-original-character
  pattern seen here.
- **argv mangling vs pipe mangling**: the previously-known gotcha was on argv (writing a
  `curl -d` payload containing literal non-ASCII punctuation). This is the same failure class
  on a pipe (reading a subprocess's stdout through another subprocess in the same shell).

## Implications for Jengo

During a REVIEW session's live-verification step (curling an app's API and eyeballing JSON),
a garbled non-ASCII character in the piped/pretty-printed output is NOT sufficient evidence of
a real bug — especially when the code under review deliberately uses a non-ASCII character
(e.g. an arrow `→` in a diff-summary string like `"effort 3→4"`). Before citing it as a finding:

1. Write the raw response to a file with `curl -o <path>` (not through a pipe).
2. Read the file in **binary mode** in Python and hex-dump the region around the suspect text.
3. If the hex matches the correct UTF-8 encoding of the intended character, the corruption is
   in the display pipeline (this session's `python -m json.tool` / bash-tool pipe), not the app.
4. Independently, a real browser (Playwright) rendering the same string correctly is strong
   supporting evidence the server-side value was never corrupted.

## Connections to Existing Knowledge

- `clickup-taskmanager-clickup-v2-comment-inline-curl-utf8-mangling-869efqmhk-task43.md` (write-side
  sibling: inline `curl -d` argv mangling)
- `jengowork-task-put-description-utf8-mojibake-task397.md` (a DIFFERENT, real server-side mojibake
  bug on a PUT description endpoint — contrast case: that one was confirmed via re-GET showing the
  corruption persisted server-side. This document's case is the opposite: re-checking raw bytes
  showed NO corruption ever happened, only the local display pipe was wrong.)

## Actionable Takeaways

- Never file a CHANGES REQUESTED (or any correctness claim) off a mangled-looking non-ASCII
  character seen through `curl | python -m json.tool` (or similar Bash-tool pipes) without
  first confirming via raw-byte inspection (`-o file` + binary read + hex) that the corruption
  is real and not a local display artifact.
- This is now a third confirmed instance of the general pattern "this host's Bash tool/MSYS
  pipe or argv layer can silently corrupt UTF-8 in transit" — treat ANY non-ASCII-looking
  garble encountered through Bash tool output (read or write direction) as suspect until
  verified at the byte level, not just the write direction previously documented.

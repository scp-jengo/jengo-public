---
title: Bash-tool console display shows valid UTF-8 (German ß/umlauts) as "�" — don't confuse with real stored-data mojibake corruption
source: Task 869eftv1y (2026-08-11/12, a client project EN/DE translation review)
type: pattern
date_integrated: 2026-08-12
tags: [verification, encoding, utf-8, mojibake, review, false-positive, bash-tool, python]
relevance_to_jengo: prevents a real-vs-artifact misdiagnosis during content-quality review that would misfire a CHANGES REQUESTED / false "MT artifact" finding
---

# Bash-tool console display shows valid UTF-8 as "�" — not the same bug as real stored mojibake

## Core Claims

1. **When a Python script run via the Bash tool `print()`s a string containing German
   sharp-s (`ß`, U+00DF) or umlauts (`ä`/`ö`/`ü`) fetched from a live UTF-8 JSON API, the
   Bash tool's captured/rendered output can show `�` (U+FFFD-looking glyphs) in place of
   those characters — even though the underlying Python string, the HTTP response bytes,
   and the live server-side data are all correctly UTF-8-encoded.** Confirmed live: a
   `requests.Session().get(...).json()` call against `/wp-json/stm/v1/posts/{id}/translations`
   returned `"genie\xc3\x9fen"` — `\xc3\x9f` is the exact correct UTF-8 encoding of U+00DF
   (ß) — but the same string printed via `print()` in a Bash-tool call rendered as
   `genie�en` in the tool output shown back to the model/user.
2. **This is a genuinely different failure mode than the already-documented real corruption
   bug** (`[[powershell-convertto-json-string-wrap]]`'s mojibake addendum, task 869eemy7z):
   that doc describes `U+FFFD` replacement characters actually being WRITTEN into stored
   ClickUp task data via a lossy PowerShell/1252 round-trip — a real, persistent data
   corruption bug, confirmed via `'�' in description`. This doc's finding is the
   opposite: the STORED data (server-side, in the HTTP response bytes) is correct;
   only the TERMINAL RENDERING of that already-correct data is lossy, because the Bash
   tool's console/codepage doesn't render certain UTF-8 codepoints. The two look
   IDENTICAL as raw text in a tool-output transcript (both show `�`), which is exactly
   why they're easy to conflate.
3. **Verified via codepoint inspection, not display:** `[hex(ord(c)) for c in s if ord(c) >
   127]` on the fetched string returned `['0xdf']` — the single correct German eszett
   codepoint, confirming the data itself was never corrupted; only `print()`'s console
   path lost fidelity.

## Key Relations

- `[[powershell-convertto-json-string-wrap]]` — the REAL mojibake/mojibake-at-creation
  bug this doc must not be confused with. That bug is about characters that survive into
  the final JSON payload; this doc is about characters that are correct in the payload
  but display wrong on this specific console.
- `[[stm-post-title-mirrors-post-content-bug-and-heading-tag-strip]]` — the task this
  finding came out of (reviewing/verifying EN/DE STM translation quality); this is the
  session that hit the display artifact while eyeballing German text for "MT artifacts."

## Implications for Jengo

- On ANY review/verification task that involves eyeballing non-ASCII text (German,
  French, any accented-Latin or non-Latin script) printed through the Bash tool: a `�`
  in the tool output is NOT sufficient evidence of a real encoding bug. It could be
  either (a) real corrupted stored data, or (b) this console-rendering artifact.
- **Before flagging "encoding artifact" / "MT garbled text" as a review finding on
  non-ASCII content fetched via a Python/Bash-tool script:** re-check with
  `[hex(ord(c)) for c in s if ord(c) > 127]` (or `s.encode('utf-8')` byte inspection)
  on the actual fetched string. If the codepoints/bytes are correct UTF-8 for the
  expected character, the data is fine — the `�` was a console artifact, not a bug to
  report. Only trust `'�' in s` (an ACTUAL U+FFFD replacement character in the
  decoded string) as evidence of real corruption.
- This matters most in exactly the highest-stakes moment: a translation-quality review
  task where the reviewer's whole job is "does this text look right" — a false-positive
  "still has an MT artifact" finding here would incorrectly send a fully-correct,
  human-quality translation fix back to `todo` for no reason.

## Actionable Takeaways

- Add a codepoint/byte check as a standard step whenever reviewing non-ASCII text through
  this Bash tool, before trusting what's rendered in the transcript.
- When documenting an encoding finding either way (real bug or false alarm), always cite
  the exact hex codepoints/bytes, not just a description of what displayed on screen —
  this is now the same standard the real-corruption doc already recommends
  (`'�' in description`), applied symmetrically to ruling a false alarm OUT.

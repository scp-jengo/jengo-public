---
title: JengoWork task API mangles non-ASCII bytes unless the caller declares charset=utf-8 explicitly — root cause, not just a workaround
source: Task 405 (2026-08-15, jengo-live-meeting, implementing a meeting-transcript draft-review pipeline that files real tasks to JengoWork board 6)
type: pattern
date_integrated: 2026-08-15
tags: [jengowork, clickup-v2-api, encoding, utf-8, mojibake, charset, task-filing]
relevance_to_jengo: any future integration that files tasks into JengoWork (board 6 or any other list) via POST/PUT with non-ASCII content will hit this silently unless it sets the charset explicitly
---

# JengoWork's task API needs an explicit `charset=utf-8` or it mangles non-ASCII bytes

## Core Claims

1. **`POST /api/v2/list/{id}/task` and `PUT /api/v2/task/{id}` on `tasks.a client project.com`
   silently corrupt any non-ASCII byte in `name`/`description` into mojibake when the
   request's `Content-Type` header is the bare `application/json` (no charset parameter).**
   Confirmed via a controlled A/B: the exact same client (Node.js `fetch()` +
   `JSON.stringify()` — not PowerShell, not any other Windows-side tool), the exact same
   literal em dash (U+2014, UTF-8 bytes `E2 80 94`), sent twice — once with
   `Content-Type: application/json`, once with `Content-Type: application/json;
   charset=utf-8`. The first came back as `â€"` (the classic UTF-8-bytes-read-as-
   Latin-1-then-re-encoded double-encoding pattern) on a live GET; the second came back
   as a correct `—`. **The fix is one header value, not "avoid non-ASCII characters."**
2. This generalizes beyond em dashes — any non-ASCII codepoint in `name`/`description`
   (accented Latin, curly quotes, any script) is at risk on any caller that doesn't set
   the charset explicitly. LLM-generated text (Dutch meeting summaries, in this case)
   routinely contains such characters even when the calling code's own literals don't.

## Key Relations

- `[[powershell-convertto-json-string-wrap]]` — documents the same *symptom* (em dash →
  `U+FFFD`/mojibake in a stored ClickUp-v2-compatible task description) but attributes it
  to "any write path that round-trips through a lossy encoding step (PowerShell 1252
  assumption, or...)" and recommends avoiding non-ASCII punctuation as the mitigation.
  This doc supersedes that mitigation with an actual root cause and fix for at least the
  JengoWork half of that API family: it is not (only) a client-side encoding accident —
  the server assumes a non-UTF-8 default charset absent an explicit declaration,
  regardless of which client sent the request. Prefer setting `charset=utf-8` explicitly
  over stripping em dashes wherever a caller controls the `Content-Type` header (a
  curl/PowerShell one-liner may not, which is why that doc's ASCII-avoidance workaround
  still has a place as a fallback).
- `[[bash-console-display-mojibake-vs-real-utf8-corruption-869eftv1y]]` — a different,
  easily-confused failure mode (terminal *display* artifact, data never actually
  corrupted). This doc's finding is real, persistent, server-stored corruption —
  confirmed via a live GET reading back the wrong bytes, not just a rendering glitch.
- `[[jengowork-testing-status-server-blocked-review-is-ceiling]]` — already has the
  full, actively-maintained writeup of the adjacent "no DELETE, `archive`/`obsolete` are
  agent-blocked" finding (its 2026-08-15 updates document tasks 401/426-430, the same
  test-artifact-cleanup situation this session hit while producing the tasks used for
  the charset A/B above) — not restated here, follow that doc for cleanup practice.

## Implications for Jengo

Any future code (not just ad hoc curl calls) that POSTs/PUTs to a JengoWork task
endpoint must set `Content-Type: application/json; charset=utf-8` explicitly, not the
bare `application/json` most HTTP client libraries produce by default from a plain
object header. This includes: `jengo-agi`'s `JengoWorkMonitor`/task-intake code if it
ever POSTs (not just polls), and any project (like `jengo-live-meeting` task 405) that
files tasks directly.

## Actionable Takeaways

- Grep any code that writes to `tasks.a client project.com/api/v2/...` for its
  `Content-Type` header and add `; charset=utf-8` if missing — cheap, no behavior
  change for pure-ASCII content, closes the whole corruption class for non-ASCII content.
  Applied in `jengo-live-meeting`'s new `fileDraftTask()` (both the JengoWork and the
  ClickUp-intake fetch calls).
- When documenting a future "mojibake in a ClickUp-v2-compatible API" finding, always run
  the charset A/B test (same payload, only the `Content-Type` header differs) before
  concluding it's a client-side encoding accident — it may be a one-header server-side
  fix instead.

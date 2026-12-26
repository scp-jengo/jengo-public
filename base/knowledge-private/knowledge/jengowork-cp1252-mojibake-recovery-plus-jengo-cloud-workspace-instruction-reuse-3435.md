---
title: JengoWork description mojibake is recoverable (CP1252 round-trip) — and jengo-cloud-workspace already has a generic "preset prompt" session mechanism
source: JengoWork task 3435 (Jengo Cloud Workspace board 31), 2026-09-14
type: discovery
date_integrated: 2026-09-14
tags: [jengowork, mojibake, utf-8, cp1252, jengo-cloud-workspace, portal, instruction]
relevance_to_jengo: Extends jengowork-task-put-description-utf8-mojibake-task397.md (which only
  covers avoiding/detecting the corruption) with a verified RECOVERY algorithm for content that
  arrives already corrupted — and separately documents a reusable, previously-undocumented
  mechanism in the Jengo Cloud Workspace portal.
---

# JengoWork CP1252 mojibake recovery + jengo-cloud-workspace instruction reuse

## Core Claims

1. **The existing mojibake doc (`jengowork-task-put-description-utf8-mojibake-task397.md`)
   documents avoidance and detection, not recovery.** Task 3435's description arrived
   ALREADY corrupted (the corruption predates this session — likely from however the task was
   originally created, not from an agent PUT), and its content was load-bearing: a ~15.9K-char
   Dutch prompt the user explicitly asked to be embedded verbatim into a product feature. Simply
   avoiding further corruption wasn't enough — the existing corruption had to be reversed.
2. **The corruption is specifically UTF-8-bytes-misread-as-Windows-1252 (CP1252), not plain
   Latin-1/ISO-8859-1** — confirmed empirically: `s.encode('latin-1')` raised
   `UnicodeEncodeError` on characters in the 0x80-0x9F range (an em-dash/arrow/curly-quote's
   UTF-8 continuation bytes land there), while `s.encode('cp1252').decode('utf-8')` round-tripped
   cleanly and produced correct Dutch text (`coördinator`, `ideeën`, `→`, `×`, `÷`, `–`) verified
   via the Read tool (not a Bash/console print, which has its own separate encoding pitfalls —
   see `bash-console-display-mojibake-vs-real-utf8-corruption-869eftv1y.md`). This matters because
   Python's `str.encode('latin-1')` is a common first instinct for "undo a UTF-8/Latin-1
   mojibake" and it will hard-fail (not silently produce wrong output) the moment the original
   text contains ANY of the common em-dash/smart-quote/arrow characters that make this
   corruption worth fixing in the first place.
3. **Recovery algorithm:** fetch the task's raw `description` via the API (`GET /task/{id}`,
   not any rendered/relayed copy of it — the orchestration dispatch prompt's own embedding of
   the same text had ALSO independently mangled it, differently, down to bare `?` characters,
   so only the direct API JSON response is a trustworthy source), then:
   ```python
   fixed = corrupted_description.encode('cp1252').decode('utf-8')
   ```
   Verify by checking for the presence of expected special characters (em-dashes, arrows,
   diacritics) and the absence of the `Ã`/`â€` telltale byte-sequences, then Read the result
   back (never trust a Bash/PowerShell console print of the fixed text — those consoles are
   commonly CP1252-configured themselves and will visually re-mangle already-correct UTF-8).

## jengo-cloud-workspace: the portal already has a generic preset-instruction mechanism

4. `portal/server.js`'s `POST /api/sessions` already accepts an `instruction` field for
   **interactive** sessions of ANY kind (`jengo`, `claude`, `codex`, `shell` — not gated to
   `claude`/headless mode the way the `apiKeyEnv`/profile path is). `createTerm()` calls
   `sendInstruction(s, instruction)` immediately after the PTY attaches, which writes the text +
   `\r` directly into the session's host-pipe — i.e. it auto-types the given text as if the user
   had typed it the moment the terminal opens. This was built for taak #2990 (provider-adapter
   layer, `send_instruction` primitive intended for programmatic/orchestration control of a
   session) and, as of this session, had **never been wired to any UI element** — `index.html`'s
   `create(kind)` function only ever sent `{kind}`, never `instruction`.
5. This makes "a button that starts a normal session but with a preset first message" a
   **pure client-side wiring task with zero server-side risk surface** — no new session kind,
   no new per-tenant launcher script (`jengo.bat`/`jengo-codex.bat` etc., which differ per
   tenant and live OUTSIDE this repo), no `adapters.js`/`server.js` changes. Task 3435 ("Jengo
   Secretary" button with a preset strategic-coordinator system prompt) was implemented exactly
   this way: `create(kind, instruction)` optionally includes `instruction` in the POST body, and
   the new button just calls `create("jengo", PRESET_TEXT)`.

## Implications for Jengo

- Any future "start a session pre-loaded with X" feature request on this repo (a different
  preset prompt, a quick-start template, a "continue where you left off" note) should default to
  this exact mechanism before reaching for a new session kind or a new launcher script — it is
  already generic across all interactive kinds.
- When a JengoWork task's non-ASCII content is load-bearing (must be reproduced verbatim, not
  just read for meaning), always fetch and inspect the RAW API JSON directly — do not trust the
  same text as it appears embedded in an orchestration dispatch prompt, which can independently
  re-mangle it through a different, lossier pathway (observed: real diacritics down to bare `?`).

## Connections to Existing Knowledge

- [[jengowork-task-put-description-utf8-mojibake-task397]] — the avoidance/detection-only sibling
  this doc extends with a recovery algorithm.
- [[bash-console-display-mojibake-vs-real-utf8-corruption-869eftv1y]] — same discipline (never
  trust a terminal print for a UTF-8 correctness check) applied here to verifying the CP1252 fix.
- [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — general repo conventions
  (foundation PR history, manual deploy) this task also relied on.

## Actionable Takeaways

- Recovering CP1252-mojibaked JengoWork text: `text.encode('cp1252').decode('utf-8')`, verify via
  Read (not console print), never via `latin-1` (will raise on the exact characters worth fixing).
- Before building a new session-kind/launcher-script for a "session with a preset prompt"
  feature on jengo-cloud-workspace, check whether `POST /api/sessions {kind, instruction}` already
  covers it — it does, for any interactive kind, as of taak #2990.

---
title: JengoWork board 6 (Meeting Agent) — bot-join tickets fork between two real, unmergeable repos
date: 2026-08-13
task: JengoWork task 403
tags: [clickup-refinement, meeting-agent, jengowork-board-6, needs-input, vault-credential-check]
---

## What happened

Task 403 ("Auto-join integration for Google Meet / Zoom") asked to evaluate a
Recall.ai-style bot-participant vs. a browser-extension approach, citing "the
existing `E:\projects\meetingassistant` experiment" as evidence option (a) was
already half-built. This machine has no `E:` drive at all (confirmed via
`Get-PSDrive`), so the cited path can't be checked directly — same shape as the
already-documented DataDrivenAI `E:/projects/approval-workflow-app` case
(`datadrivenai-eventbus-board-repo-and-subsystem-map.md`): don't treat a missing
local path as unverifiable, resolve it via `gh repo list <org>` instead.

## The two real repos

- `<github-org>/jengo-meetingassistant` (pushed 2026-06-14, stale ~2 months) — the
  actual "existing experiment" the ticket meant. Joins Google Meet as a visible
  bot via Recall.ai, wake-word Q&A, voice replies. Needs **3 new external
  accounts** (Recall.ai, Anthropic, ElevenLabs) plus a public webhook URL
  (ngrok/reverse-proxy) to run at all. Its own docs are internally inconsistent
  about the AI/TTS stack (`.env.example` implies OpenAI GPT-4o + OpenAI TTS;
  `QUICKSTART.md`'s architecture diagram says Claude + ElevenLabs) — read
  `server`/`src` code directly if this repo is ever revived, don't trust either
  doc alone.
- `<github-org>/jengo-live-meeting` (pushed 2026-08-12, actively developed) — the
  repo already resolved as board 6's real target (task 362, documented in the
  `clickup-refinement.md` board table). Browser-based: WebSocket rooms, Whisper
  transcription via `POST /api/transcribe`, wake-word tool-calling agent. No
  bot-join capability at all today — capture is always manually started
  (`MediaRecorder`/`toggleSystemAudio()` in the browser tab).

These are NOT two versions of the same thing — they're separate stacks solving
the same problem differently, and a ticket that name-drops "the meeting
assistant" or "the existing experiment" without a repo name can mean either one.

## Vault check that resolved the decision

`python vault-api.py project-creds` (the "API keys for tools" project) has an
ElevenLabs credential but **no Recall.ai credential** as of 2026-08-13. This is
concrete, checkable evidence that option (a) is not a quick flip of a switch —
it needs a brand new paid account/credential, on top of reviving a 2-month-stale
codebase with internally-contradictory docs.

## Disposition applied

This is exactly the "choosing between overlapping repos/tickets" `needs input`
example in the refinement skill's own gate rule — not a predecessor chain (which
would stay `refined`). Wrote the full Problem/Solution/Done-when spec covering
both options with the concrete tradeoffs above in Technical notes, posted one
comment naming the fork, moved to `needs input` rather than `refined`.

## Reuse

Any future Meeting Agent (board 6) ticket that assumes bot-join / Recall.ai
capability already exists or is a small lift should re-check the vault
credential first — if still absent, that's an immediate concrete fact for the
spec, not something to re-derive from scratch. Sibling tickets 400/402/404/405
were filed the same session from the same live-meeting transcript (task 364's
self-filing mechanism actually working) — none of them currently reference the
bot-join fork, but if a later one does, this doc has the answer already.

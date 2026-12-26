---
title: Task 5129 (Jengo Hub USB microphone as Jengo Meet audio) - a Meet API key can start/end a meeting but cannot consent or upload; /api/transcribe checks consent only AFTER Whisper; the Hub is one more source on the planned 4109 ingest and 4112 consent rules
source: JengoWork task 5129 (backlog refinement, board 6), <github-org>/jengo-live-meeting origin/develop eb1868d (lib/api-keys.js, server.js, public/index.html, lib/retention.js, lib/live-rooms.js), sibling tasks 4109 / 4112 / 4208 / 5035 / 5123 / 5124-5131
type: pattern
date_integrated: 2026-10-08
tags: [jengo-live-meeting, jengo-hub, assistant-gateway, consent, api-key, ingest, usb-microphone, refinement, auto-promotion]
relevance_to_jengo: any work that feeds audio or text into a Meet meeting from something other than a signed-in browser (Hub, Alexa, Android 4106-4113, MCP), and any privacy claim of the form "consent is enforced server-side"
---

# Core Claims

1. **A key-holding client can start and end a meeting and do nothing else.** `lib/api-keys.js` allows GET on a short read list and, with the `meetings` scope, exactly two POSTs (`/api/meetings`, `/api/meetings/:id/end`). `POST /api/transcribe` answers 403 to a key. Consent (`join` with `consent:true`), the recording flag and transcript lines exist only on the browser WebSocket, which needs the `jm_session` cookie when IAM is on. So a headless Hub cannot consent, announce recording, or deliver a single line with today's surface.
2. **"Consent is enforced server-side" can be only half true.** If the consent check runs after the audio has been sent to the transcription provider, the audio of a person who did not agree has already left by then (it is only not stored). For any new ingest, especially a room microphone that cannot exclude anyone, the check has to come BEFORE the provider call. Candidate follow-up filed on the consent task.
3. **Do not build a second ingest.** 4109 (planned) already specifies the resumable, idempotent chunk ingest (index, idempotency key, ack after durable receipt, finalize, source/capture_mode metadata) and 4112 (planned) says non-browser capture inherits the existing consent and retention rules. The Hub is another `source` on those two contracts. What 5129 adds: a consent record from a device (who, when, how=hub-voice), a `waiting-for-consent` state, a device indicator in `recordingState`, the unknown-speaker label (5035, `UNKNOWN_SPEAKER = 'Gesprek'`), a visible gap marker, and the Gateway start/confirm/stop/status commands.
4. **A room mic cannot exclude a non-consenting person.** The browser model ("you can join without agreeing - your audio is then not transcribed") does not transfer. The honest rule is: the starter confirms after a spoken or visible notice and vouches that people present were told; the docs must say so. Options posted on the task: A two-step start (default), B blanket consent at pairing, C browser-gated.
5. **Audio is never written to disk on the server** (`multer.memoryStorage`, 10 MB), so "retention" for the Hub is: transcript and consent record follow `lib/retention.js` (consent lives in `*.drafts.json`), and the Hub's own buffer must be cleared after ack or discard.
6. **The browser's chunking is the reference for the Hub:** voice-activity gated, 1.5 s minimum to 15 s maximum, partial snapshots about every 2 s (`public/index.html`). Express 4 ends the whole server on a rejected async handler (see the 5049 review note), so the ingest handler must catch everything.

# Process finding (recurrence)

The pipeline promoted 5129 backlog -> refined at 22:45 with the raw Dutch description untouched (risk newly 25, seeded value 8 / effort 5 / intent 95 kept, `refinement_status` valid). Same thing as task 5130 an hour earlier: it is the whole Hub batch (5124-5131), imported with template scores. My pre-PUT status check, built as an assert in the same command that would have written the PUT, stopped the write. Handled exactly like 5130: attachments (proposed spec + full design) plus one comment, no PUT of description, status or scores. See [[jengo-hub-5130-voice-orchestration-is-delta-on-5122-agi-has-no-llm-client-pipeline-autopromoted-mid-session]]. Second instance, so treat "Hub-batch ticket arrives at refined with raw text" as expected, not as an accident.

# Cross-Connections

- [[jengo-assistant-gateway-5122-repo-exists-skeleton-agi-link-cannot-work]] - the Gateway side (repo skeleton, hard predecessors 4197/4199/4200).
- [[jengo-live-meeting-express4-async-route-rejection-ends-whole-meeting-server-5049-review]] - ingest handler gotcha.
- Task 5123 (Alexa) plans `GET /api/meetings/:id/status`; 5129 reuses it so the two do not add the same route twice.
- Task 4208 holds the passive-capture vs active-command boundary; 5129 implements only the passive branch for meeting audio.

# Actionable Takeaways

- Before writing "consent is enforced" into a spec, find the order of the check and the provider call.
- For a ticket that says "reuse #N" or "feed Meet", read the Meet key surface first: what a key may call decides the architecture.
- Hard predecessors for 5129: 4109, 4112, 5125, 5126, 5127, 4197, 4199. Scores I would set: value 13, effort 8, risk 55, intent 70 (not applied; the pipeline owns the numbers until a human or a later session rewrites them).

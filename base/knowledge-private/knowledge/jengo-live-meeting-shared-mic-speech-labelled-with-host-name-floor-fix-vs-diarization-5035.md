---
title: jengo-live-meeting labels a whole room's speech with the recording browser's name - floor fix (no guessing) is separable from real diarization, and OpenAI now has a same-key diarize model (task 5035)
source: JengoWork board 6 task 5035 (backlog refinement), 2026-10-07; follows task 3717
type: pattern
date_integrated: 2026-10-07
tags: [jengo-live-meeting, speaker-attribution, diarization, refinement, board-6, 3717, 5035, gpt-4o-transcribe-diarize]
relevance_to_jengo: a reporter's "the system should not assume X" is a floor requirement that needs no vendor decision; split it from the upgrade and check whether an earlier decision proposal's premise has changed
---

# What happened

the owner reported on 5035 that meetings are still recorded as if the host says everything while several people are talking,
and that the system should not assume the host speaks when it cannot tell people apart. He pointed at an earlier task (3717,
`someday`) as "not solved yet".

# Code facts on origin/develop (== origin/master, 2026-10-07)

- The speaker of a spoken line is `room.participants.get(peerId)?.name || 'Gesprek'` in the WS `transcript` handler. One
  browser = one recorder = one name, whatever voices the mic hears. An in-person meeting on the host's laptop is therefore
  100 % the host.
- `toggleSystemAudio()` connects the shared tab/screen audio into the SAME `MediaStreamDestination` as the mic, so remote
  participants played through the host's machine are also tagged with the host's name (3717's second half, never built).
- The extraction prompt no longer says "no speaker recognition" (removed 2026-09-16, commit cc5e82a); it now says "use the
  speaker names in the transcript". That makes the mislabel worse: every action item gets attributed to the host with the
  prompt's blessing. The 3717 refinement of 2026-09-19 still cited the stale prompt line at server.js:1293, so it most likely read the
  ambient checkout instead of origin/develop (hypothesis, not verified).
- Consent is per participant device, uploads are memory-only (`multer.memoryStorage`): the server stores no audio.

# Findings worth reusing

1. "Do not assume" is a floor, separable from "know who". The floor (an explicit Only me / Several people answer per device,
   system audio counts as shared, unanswered = unattributed, reuse `UNKNOWN_SPEAKER`) needs no vendor, GPU or credential and
   was refined to `refined` (value 13, effort 5). Real diarization stays a decision.
2. An earlier Decision proposal can go stale in its premise. 3717's proposal said no diarization-capable service had a vault
   credential. Since then OpenAI documents `gpt-4o-transcribe-diarize` (same API key as our existing calls): diarized_json,
   `chunking_strategy` required above 30 s, no prompt support, up to 4 reference clips mapped to names (2-10 s each). Our live
   model `gpt-transcribe` (released 2026-07-28) has no speaker labels or timestamps. Labels are only reliably consistent
   inside one request, so it fits an end-of-meeting pass, which requires the server to start retaining audio (new consent
   and retention question). Quality on Dutch/English/Swahili code-switching is untested.
3. Agent-written status comments can contradict the human's actual answer. 3717's last comment said the owner still had to
   decide the vendor while his own comment above it said "we will do B but later". Read the human's comments before
   believing the summary comment on top.

# Reuse

Before refining any "who said what" ticket on this repo: grep origin/develop (not the ambient checkout) for the speaker
resolution sites, and check the diarization option list against current OpenAI docs. Android task 4107's "Conversation
(shared microphone)" capture mode should set the same shared-device flag. 4669 (blocked) should reserve the unknown label.
Related: [[jengo-live-meeting-host-gated-transcript-and-no-participant-audio-869task404]],
[[jengo-live-meeting-stale-ai-system-prompt-contradicts-shipped-feature-3717]].

---
title: jengo-live-meeting Alexa voice start (5123) - an Echo skill is a remote control, not a microphone; consent is already enforced server-side; the JengoWork description cap bit again
source: JengoWork board 6, task 5123 refinement session, 2026-10-08
type: pattern
date_integrated: 2026-10-08
tags: [jengo-live-meeting, alexa, echo-dot, consent, api-keys, refinement, jengowork-description-cap]
relevance_to_jengo: the next voice/device-trigger ticket on the meeting tool (Google Home, Siri shortcut, physical button) has the same shape - a remote control over the existing meetings-scope key - and the same trap of speccing it as if the device were an audio source; also the 2485-char description cap on refinement PUTs
---

# What the ticket asked and what the code already gave

Task 5123 ("Alexa, start een meeting" + can an Echo Dot be the microphone?) looked like a new
product. Reading origin/develop of <github-org>/jengo-live-meeting showed most of it exists:

- `POST /api/meetings` creates a room (title, context, type, hostName, projectBoardId); the first
  person to join becomes host. `POST /api/meetings/:id/end` ends it. Both are reachable with a
  `jm_` key that has the `meetings` scope (task 3929, `lib/api-keys.js` CONTROL list).
- Consent is enforced on the server, not just shown: a `consents` Map per room; the `recording`
  and `transcript` WebSocket messages are refused with `no-consent` unless that peer joined with
  `consent: true`. The lobby has the consent checkbox and a "Join without recording me" button,
  and `recordingState(room)` is broadcast so everyone sees who is recording. So "no hidden
  recording, clear indication, participant consent" needs no new mechanism - the Alexa feature
  only has to avoid becoming a second door around it.
- README line "Nobody is asked for consent before being recorded" is STALE (the checkbox exists in
  public/index.html). Refinement flagged it for the implementer.
- Gaps that are real: no REST status endpoint (recordingState is WebSocket-only), so "meeting
  status" needs `GET /api/meetings/:id/status` added to READABLE; rooms nobody joins are discarded
  after 10 min (`EMPTY_ROOM_GRACE_MS`), so Alexa's reply must say so; join link is `<base>/#CODE`.
- The local checkout is `master`, 24 commits behind; all reads were done with `git show
  origin/develop:<path>` (same trap as the 3049 note).

# Alexa facts the spec rests on (verified from docs search, not from a device)

- A custom skill receives an IntentRequest - Alexa's own speech recognition turns the utterance
  into intent + slot TEXT. The skill never gets microphone audio. The docs' "audio" pages are all
  about playing audio TO the user. Absence of a capture API is why the spec says "expected: not
  supported, confirm with a real-device spike" instead of asserting it as proven.
- A custom skill needs an invocation name, so a bare "Alexa, start a meeting" cannot be a custom
  skill's phrase; "ask Jengo Meet to start a meeting" can, and an Alexa Routine with a custom
  phrase can wrap it. A spoken title arrives as text through an AMAZON.SearchQuery slot.
- Account linking is OAuth 2.0 authorization-code grant; IAM (OpenIddict) could serve it later.
  v1 recommended: one meetings-scope key held as a skill secret + allow-list of Alexa user ids.
- A development-stage skill runs on devices of the developer's own Amazon account without
  certification. No Amazon/Alexa credential exists in the vault, and an agent cannot do a
  physical Echo spike - that Done-when item is marked HUMAN in the task.
- Alexa+ AI-native SDKs were announced Feb 2025; nothing found says they expose audio. The spike
  should look at that explicitly.

# Process lessons

- The refinement prompt sets a hard cap of 2485 chars on the description (I did not test whether
  the server enforces it). I drafted 3644 and needed four trims because I counted AFTER drafting. Count inside the PUT script (Length check before the call) and
  write Technical notes last and short - they are the first thing worth cutting.
- The task arrived pre-seeded (value 8, effort 5, intent_confidence 95, zero comments) from the
  extraction pipeline. Treated as unscored: set value 5 / effort 8 / risk 30 from this session's
  reading and moved intent_confidence 95 -> 70 with the reason in a comment.
- The task URL's id (`hX4EnPnc5u`) is the PUBLIC id; `/api/v2/task/<public id>` returns the SPA
  HTML with HTTP 200. Use the numeric id from the prompt (see the 4093 note).
- On this host the Bash tool had no git, python, cat or head on PATH this session; PowerShell had
  all of them. Do not burn calls on Bash PATH fixes.

# Connections

Sibling Alexa tickets share ONE human prerequisite - an Amazon developer account plus the Echo on it (5120, 5121, 5123): one answer from the owner unblocks all three. [[taskmanager-notification-service-5121-refined-extends-routing-core-alexa-proactive-events-fixed-schemas]] is the outbound direction (Alexa proactive events are fixed schemas); 5123 is the inbound remote-control direction.

[[jengo-live-meeting-mcp-control-3929-opt-in-key-scope-fake-openai-base-url-and-8dot3-tmpdir-libuv-crash]],
[[jengo-live-meeting-api-key-auth-live-but-no-key-ever-minted-4000]],
[[jengo-live-meeting-express4-async-route-rejection-ends-whole-meeting-server-5049-review]],
[[jengo-live-meeting-local-checkout-behind-origin-hides-recently-merged-files-3049]],
[[jengowork-public-id-resolution-via-boards-plus-tasklist-lookup-4093]]

---
title: Fanya (5712) - persona on the Jengo Hub; reading the shipped config against the code found four go-live blockers nobody had listed
source: task 5712 (JengoWork board 1), gateway PR #24 (docs/fanya.md), read of jengo-assistant-gateway develop @ ad5bb90 and the deployed copy in C:\stores\jengo-assistant-gateway\app
type: discovery
date_integrated: 2026-10-18
tags: [fanya, jengo-hub, assistant-gateway, micagent, wake-word, privacy, consent, approval-gate, orchestration, disk-full]
relevance_to_jengo: a "launch the voice assistant" ticket looked like a decision plus a test; the real risk was in config-vs-code gaps that only show when you read both
---

# Fanya (5712): what the decision task actually left open

## Core claims

1. **Decision recorded (2026-10-18): option A.** Fanya is a persona on the existing Hub (MicAgent -> Gateway
   `/api/audio/stream` -> shared assistant pipeline -> AGI), not a new pipeline or board. Wake phrase
   "hey fanya" (bare "fanya" fails the 0-false-trigger target: 15 genuine Swahili hits plus fuzzy
   conjugations in 86 real meetings). v1 = the pilot user's hub PC. The code fix is task 5849 (board 78);
   5712 itself only carries the decision, the doc and the done-when tracking. Do not rebuild 5849 under 5712.
2. **`scripts/<pilot>/appsettings.local.json` ships `Activation:Mode=AlwaysOn`.** In that mode the VAD alone
   starts recordings, so every stretch of speech leaves the house. The Gateway never checks the wake word
   (`wakeWord` is only passed through as metadata; grep `wake` in `src/JengoAssistantGateway` = one field).
   Wake gating on the Hub path exists only on the device (`Activation:Mode=WakeWord` + an external detector
   in `Activation:WakeWord:Command`; the MicAgent has no built-in detector and defaults the phrase to "hey jengo").
   So setting `WakeWord:Phrase` alone in the pilot config changes nothing.
3. **The only indicator configured there is `Indicator:Console`** (a journal line). On a headless PC that is not
   a visible "listening" signal; LED/GPIO command, state-file display or an earcon needs a hardware choice (5124).
4. **The live gateway predates the audio pipeline.** The DLL in `C:\stores\jengo-assistant-gateway\app` (built
   2026-10-17 08:56) has no `AudioHub`, `VoiceTurnDispatcher` or `ApprovalGate` types and its appsettings has no
   `Audio` section, although PR #10 (audio) merged 16-10. The pilot config points at it, so the round trip
   cannot work until develop is deployed (needs explicit permission, orchestration deploy rule).
5. **The approval gate holds on the Hub path, not on the laptop sidecars.** The pipeline never gives a device token
   `assistant.approve`; a change needing approval returns `requiresApproval`/`approvalUrl` and speech never says it is
   done. `tools/claude-brain/brain.py` (Claude Code with `bypassPermissions`) and `tools/voice-agent/agent.py`
   (`run_powershell`, starts Jengo sessions) run around it, guarded only by a spoken "yes" and a loopback bind. Fine on
   the owner's laptop, wrong as the AGI backend (`Agi:BaseUrl`) of a household device.
6. **Data handling facts (verified in code):** no audio or transcript is written to disk by MicAgent or by
   `src/JengoAssistantGateway/Audio`; logs carry ids/bytes/errors; the session store keeps ids/capabilities/referents,
   not earlier turn text; audit rows hold event/decision/who (not transcripts), kept 30 days (noise) / 365 days
   (decisions). STT/TTS go wherever `Audio:Stt:BaseUrl`/`Audio:Tts:BaseUrl` point (local faster-whisper sidecar vs hosted).
7. **The Speech & Expression Library (task 4213) is design only** (docs in `jengo-components`); v1 speech out is the
   Gateway TTS provider (`ITextToSpeech`).

## Process lessons from the same session

- **C: on the dev host had 75-170 MB free** (fluctuating). Nothing was built; the worktree was docs-only (the whole
  tracked tree of the gateway is 1.3 MB). A docs-only PR is still a legitimate deliverable on a full disk, but say
  "not built" plainly and check that no test enumerates the new file (here only `docs/protocol` and `docs/alexa` are read).
  Probe: `Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='C:'"`; `Get-PSDrive` showed `0.00` free which is easy to misread.
- **Artifacts cited in comments can live on another machine.** The corpus test dir `<jengo-root>\temp\fanya-waketest-1018\`
  does not exist on the dev server (no E: drive); it belongs to the machine that ran the test. Do not call it "on the dev host".
- **JengoWork review move over API key for a <github-org> PR** (see
  [[jengowork-agent-review-move-needs-busy-hop-comment-and-manually-linked-pr-evidence-gate-3833]]): todo -> review is 403
  ("not in the allowed transitions"); `busy` works; then gate `comment` (post AFTER busy); then gate `completion_evidence`
  `pr_or_attachment`: `POST /api/items/{id}/github/references` with the PR URL fixed it at once. For
  `<github-org>/jengo-assistant-gateway`, `GET /api/items/{id}/github` resolved the manual PR (title, state `open`) even with
  `"configured": false`, so the private-repo dead end from 3833 did not apply here; the PUT then succeeded with
  `implementation_confidence` in the same call.
- Finding the sibling that owns the code: the dependent task (5849) was not in the API's board list; scanning
  `GET /api/v2/task/{id}` upward from the last known id and filtering names by topic words found it in ~100 calls.

## Connections

- [[jengo-assistant-gateway-4197-v1-contract-pr4-in-review-wip-was-behind-stub-pr]] (the shared pipeline Fanya reuses)
- [[gateway-device-token-is-bearer-jwt-forwarded-to-lango-and-shared-cache-key-5195]]
- Always-on listening precedent: Living Provenance gallery #3341 (simulator only, no real microphone)

## Actionable takeaways

- Before declaring an always-listening device "ready", diff its shipped config against what the server code actually enforces.
- Any doc about an always-on microphone must state, per activation mode, what leaves the machine.
- Open items after PR #24: matcher fix (5849) + switching the pilot config to `WakeWord` with a phrase-capable
  detector; visible indicator; deploy develop to the live gateway; manual spoken round trip on the real PC.

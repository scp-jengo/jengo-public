---
name: sinema-3153-record-screen-refined-hard-predecessors-3109-3111
description: Refined Sinema task 3153 (record_screen tool) — confirmed its scope is exactly this one tool (not 3111's tool surface), found the reusable Ffmpeg process pattern and AssetInfo provenance model to build it on, and recommended Playwright's native video recording over a headless-window ffmpeg-capture approach.
metadata:
  type: project
---

Task 3153 is the `record_screen` sibling in the `docs/agent-sessions.md` split
(see [[sinema-design-doc-split-into-sibling-tasks-check-titles-before-scoping-3155]]).
Its own GET confirmed the title/description are literally about `record_screen` — no
ambiguity with sibling 3111 ("tool surface: shell, file edit, probe_media, list_assets,
publish, ask_user"), which explicitly does NOT list `record_screen`.

## Correction to a same-day misread

A sub-agent dispatched to survey the codebase during this refinement inferred "record_screen
= task 3113" from a different note's phrase "still-unrefined siblings: 3113, 3115, 3116, 3151,
3152, 3153" — that list is just unrefined sibling IDs, not a tool-to-ID mapping. The design-doc-
split note ([[sinema-design-doc-split-into-sibling-tasks-check-titles-before-scoping-3155]]) is
the authoritative mapping and states plainly: "3153 (record_screen)". Task 1113 was never
fetched or checked — don't propagate a sub-agent's inference over a direct, already-confirmed
GET + an explicit prior mapping doc.

## What's reusable today

- `Ffmpeg` class in `backend/Sinema.Api/Services/RenderService.cs` (`ExtractFrame`,
  `DecodePcm`, `Probe`) — real `ProcessStartInfo`/`Process.Start` pattern against configurable
  `FfmpegPath`/`FfprobePath`. This is what a `record_screen` mp4-transcode/duration-verify step
  should call, not reimplement.
- `AssetInfo` (`backend/Sinema.Api/Models/ProjectModels.cs:33`) already has a provenance-
  metadata pattern per asset type (`ImageryMeta`, `DialogueMeta`, `VideoMeta`, `SfxMeta`) keyed
  by a content/prompt hash so unchanged inputs aren't regenerated. A future screen-recording
  provenance type (script hash) would follow the same shape — but that registration wiring
  belongs to sibling 3111's `publish` tool, not to 3153.

## What's genuinely missing

Zero hits anywhere in `backend/`, `tools/`, or `samples/` for Playwright/Puppeteer/Selenium or
any screen-capture code. ffmpeg in this repo is used only for rendering/probing, never capture.
This confirms `record_screen` needs real new capability, not a wrapper around something that
already exists.

## Scoping decision

HARD PREDECESSORS: 3109 (session workspace — needs somewhere to write the clip) and 3111 (tool
surface/dispatch — registers this as the callable tool). Both confirmed still `refined` with
zero code as of 2026-09-14 (same pattern as [[sinema-agent-production-session-cluster-plus-jengo-agi-reuse-3116]]).
Scoped 3153 to build the recording capability as a standalone service now (script schema +
browser walkthrough + mp4 output + ffprobe verification), to be wired into the tool surface once
3109/3111 land — the same "build the reusable piece now, thin-wire later" shape used by 3115
(narration) and 3155 (mixed-source policy). Recommended (not mandated) Microsoft.Playwright's
built-in browser-context video recording over a headless-window ffmpeg `gdigrab` capture, since
Playwright avoids inventing a display-capture mechanism for a headless browser at all — the
design doc explicitly leaves free choice of commands to the implementer, so this is a
recommendation in Technical notes, not a spec constraint. v1 scoped to browser walkthroughs
only (matches the design doc's own stated basis); desktop-app capture (outside a browser) was
cut as out-of-scope, not silently assumed.

Value 8 / effort 8 kept from the task's pre-existing (unexplained) values after independent
re-derivation this session — they were not blindly trusted, and they don't match either of the
two previously-confirmed stale-copy triplets on this board (13/8/85 on 3109/3111 originally).
intent_confidence raised 80% -> 82%.

## Connections

- [[sinema-design-doc-split-into-sibling-tasks-check-titles-before-scoping-3155]]
- [[sinema-3111-tool-surface-verify-already-exists-claims-plus-duplicated-scores]]
- [[sinema-agent-production-session-cluster-plus-jengo-agi-reuse-3116]]

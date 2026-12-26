---
title: Jengo Desktop has no voice, push-to-talk, screen pointing or ambient widget (v0.10.0) - and Hey Clicky / Voice OS meeting claims did not all survive a primary-source check
source: JengoWork task 4797 (board 11, Jengo Desktop), refinement session, 2026-10-03
type: pattern
date_integrated: 2026-10-03
tags: [jengo-desktop, hey-clicky, voice-os, interaction-layer, vendor-claims, mcp, windows-vs-mac, refinement]
relevance_to_jengo: any follow-up ticket about push-to-talk, screen-context, notch/ambient widget or "use Hey Clicky / Voice OS instead" starts from this gap map and these verified vendor facts
---

# Jengo Desktop interaction-layer gap map, and what Hey Clicky / Voice OS actually are

## Core claim

Task 4797 (from meeting 3XZQVL, 2 Oct 2026) asked whether Jengo Desktop should absorb the
"Hey Clicky" interaction style or whether the team should use Hey Clicky / Voice OS instead.
Two things decided most of it before any design work:

1. **Platform.** Hey Clicky is macOS 14.2+ only (Windows = waitlist, no date; its "notch" is
   the MacBook hardware notch). Jengo Desktop is Windows. "Replace Jengo Desktop with Hey
   Clicky" is therefore not an option for the Windows machines at all; only "alongside" (Mac
   users such as a team member) or "build the equivalent" are.
2. **What the meeting relayed vs. what the vendors publish.**
   - Voice OS: the meeting analysis said it "supports Windows, Claude Code, Codex and MCP
     servers". voiceos.com's own MCP post says VoiceOS *connects to MCP servers* (it is an MCP
     **client**); Claude Code / Codex / Cursor appear there as clients of a *different* MCP server
     (an Android phone). Screen-looking is described for Mac only, and the home page only offers
     "Download for Mac" although the page title says "Mac & Windows". "Voice OS can drive our
     repos through Claude Code" is NOT supported by the public pages.
   - Hey Clicky "drives Claude Code in the terminal": not on the product page or changelog; a
     third-party review (hokai.io) says it is GUI/screen based. Unconfirmed until demoed.
   - What IS confirmed (changelog): hotkey + screen pointing (v1.0.26), notch (v1.0.15), computer-use
     agents (v1.0.10), named persistent "Clickys" and custom MCP connectors by URL or local command
     (v1.0.49), multi-account connectors (v1.0.53, 2 Oct 2026). Data goes to Anthropic, OpenAI,
     Deepgram and Cerebras; pricing Free / $20 / $100 per month.

## Jengo Desktop at v0.10.0 (read from origin/develop @ e24f7c0)

| Capability | State | Evidence |
|---|---|---|
| Global hotkey | PARTIAL - Win+J toggle (fallback Ctrl+Alt+J, optional Win+S) via `RegisterHotKey` = key-down only, no hold-to-talk | `Shell/LauncherForm.cs`, `TrayApplicationContext.cs` |
| Voice (STT/TTS/mic/wake word) | MISSING; WebView2 has no mic `PermissionRequested` handler | grep over `src` |
| Screen context | PARTIAL - delegated to the external Windows UI Bridge (localhost:27184, per-window screenshot/UI tree/click/type). No full-screen capture, no overlay/highlight/pointer. `ConsentGrant` has a `screenContext` category that nothing captures under | `Host/DesktopControlService.cs`, `ConsentGrant.cs` |
| Widget | PARTIAL - borderless top-most WebView2 launcher, top centre of primary screen, opaque, hides on focus loss/Esc, not draggable. No ambient/notch widget | `Shell/LauncherForm.cs` |
| Agents | PARTIAL - one blocking intent-routing call (`TASK:` prefix = background task), workers claude-cli / codex-cli / openai-api, one task at a time, no per-task-type agents; balloon shows only "#id title", not the summary | `Host/Program.cs`, `TaskRunner.cs`, `OpenAiApiWorker.cs` |
| MCP | PARTIAL - no client/server code; spawned `claude` can use the user's own MCP servers only through `--allowedTools` entries | `SettingsStore.cs` |
| Claude Code | PARTIAL - headless `claude -p` stream-json only, no visible terminal, no resume | `Host/ClaudeCliWorker.cs` |
| Safety | PARTIAL - PolicyEngine = consent for server-initiated data requests; real approval flows only for the file organizer and the JengoWork approvals inbox. Nothing for confirm-before-act on voice, speaker verification or screen-text prompt injection | `PolicyEngine.cs`, `OrganizerApprovalService.cs` |
| Docs | PLAN/ARCHITECTURE mention none of voice, screen context, overlay, notch; README still says v0.1 | repo root |

Not verified: whether the UI Bridge (separate repo) has a highlight/pointer endpoint.

**Addendum 2026-10-03 (task 4800):** the "Voice ... MISSING" row is true for `origin/develop` only. Branch
`feat/voice-wake-word` (PR #49, commit 7311efd, unmerged) adds a local wake-word + dictation + TTS layer on
Windows `System.Speech`, default off. Still missing even there: hold-to-talk, Mac engine, confirm-before-act.
See [[jengo-desktop-mac-port-strategy-and-parallel-voice-branch-4800]].

## Reusable lessons

- **Check platform availability on the vendor's download page before any feature comparison.**
  Page titles and marketing copy ("Mac & Windows") can outrun the actual download options.
- **When a meeting relays an AI-generated or read-aloud analysis of a product, verify the
  direction of each integration claim** (is the product an MCP *client* or *server*? does it
  *drive* Claude Code or merely *appear alongside* it?). "Supports X, Y and Z" is often a
  concatenation of three separate sentences about different things.
- **A research/"investigate" ticket on JengoWork can keep its findings out of the 2485-char
  description:** upload a markdown file with `POST /api/items/{id}/attachments` (re-GET the same URL to
  confirm the name is listed) and reference it from the description. A later description PUT cannot
  destroy it.
- Local jengo-desktop checkout was behind origin (develop by 1, main by 3); reading `origin/develop`
  was mandatory (see [[jengo-desktop-base-clone-main-stale-vs-develop-trunk]]).

## Cross-links

[[jengo-desktop-node-commands-unconsumed-plus-single-arg-string-constraint]] (server-built, client-unconsumed
pattern) - [[jengo-desktop-claude-code-status-detection-1041]] - [[jengo-desktop-approvalswindow-twin-pattern-for-oidc-gated-integrations-3230]]
(the only existing approval UI a voice-triggered agent could reuse).

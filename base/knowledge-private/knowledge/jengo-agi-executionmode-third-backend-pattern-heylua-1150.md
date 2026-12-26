---
title: Jengo AGI's ExecutionMode (CLI/API) is a reusable pattern for adding a third agent backend; heylua.ai is not a repo-editing coding CLI
source: JengoWork task 1150 (board 1), backlog refinement, 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [jengo-agi, execution-mode, agent-coordinator, emotion-chat, heylua, lua, third-party-tool-shape, refinement]
relevance_to_jengo: names the exact extension points for adding a new agent backend to Jengo AGI's dispatch, and corrects a plausible misreading of an external product's capability that would have derailed implementation.
---

# Jengo AGI's dual-backend dispatch is a template, and heylua.ai is a different kind of tool than it sounds like

## Core Claims
1. `AgentCoordinator` already supports TWO ways to finish a dispatched task, not one:
   `ExecutionMode.CLI` (spawns the Claude Code CLI via `jengo-system-private/jengo.bat`) and
   `ExecutionMode.API` (POSTs the dispatch prompt to an external HTTP service called
   "emotion-chat", backed by `_apiModel` = `gpt-4o` — this is almost certainly what a ClickUp/
   JengoWork ticket means when it says "ChatGPT" as an existing agent option, even though the
   literal string "ChatGPT" appears nowhere in `AgentCoordinator.cs`). Shipped under old ClickUp
   task IDs `869ct2h3m`/`869ct2h4j` as "Hybrid Agent Mode" (see
   [[jengowork-task-602-duplicate-of-shipped-hybrid-agent-mode]]).
2. The API-mode integration (`Services/EmotionChatClient.cs`) is a clean, copyable template for
   any future third backend: `IsConfigured` derived from a `BaseUrl`-style config key (dormant,
   not crashing, if unset), `SendMessageAsync` POSTing `{message, sessionId}` and returning
   success/response/tool-call-count, and a short-timeout `CheckHealthAsync` used to health-gate
   mode switches. `Program.cs` applies that health-gate/fallback-to-CLI logic in exactly three
   places: persisted-mode startup load (~L264-310), `GET/POST /api/execution-mode` (~L933-970),
   and `POST /api/configuration` save (~L1058-1147) — a new backend needs the identical
   treatment in all three, not just one.
3. heylua.ai ("Lua") — the specific external tool named in task 1150 ("I want to use Lua/heylua
   as an agent for finishing tasks besides claude code or chatgpt") — is a TypeScript "Agent OS"
   for BUILDING custom agents that call third-party APIs (GitHub, Slack, Linear, Discord, etc.,
   250+ services) via hand-written TypeScript tools (`lua init`, `lua auth configure`, `lua
   chat`/`lua test`). It exposes an `Agents.invoke()` HTTP API and webhook triggers
   (docs.heylua.ai/api/overview) for calling an ALREADY-BUILT Lua agent externally. It is
   structurally NOT a repo-aware, file/git/shell-capable coding CLI like Claude Code or OpenAI's
   Codex CLI — there is no evidence in its docs of an out-of-the-box "point me at a repo, read
   the code, edit files, run tests, open a PR" capability the way Claude Code has.

## Key Concepts
- **Execution-mode extension point**: adding a new agent backend to Jengo AGI's dispatch is a
  three-part change (enum value + client class mirroring `EmotionChatClient` + the same
  three-spot health-gate/fallback wiring in `Program.cs`), not a rearchitecture. This is now a
  known, low-risk shape for any future "add agent X as a backend" request.
- **Product-capability verification before spec-writing**: a ticket naming an unfamiliar
  external tool as if it's a like-for-like substitute for an existing capability (here: "use
  Lua besides Claude Code or ChatGPT," implying Lua = another repo-editing coding agent) needs
  its ACTUAL capability model checked (WebSearch on the vendor's own docs) before drafting
  acceptance criteria — the tool can turn out to be a different category of product entirely.
  Guessing the wrong category would have produced Done-when items that are either unbuildable
  or silently reinterpret the ask without surfacing that reinterpretation.

## Key Relations
- Builds directly on [[jengowork-task-602-duplicate-of-shipped-hybrid-agent-mode]] — that doc
  records that emotion-chat/API mode already shipped; this doc records the SHAPE of that
  shipped pattern as a reusable template, plus the file:line map current as of 2026-09-01.
- Distinct from `jengoagi-dispatch-prompts-are-hardcoded-csharp-not-skill-files-1116.md` (that's
  about prompt CONTENT being hardcoded C#, not about which backend PROCESS runs the prompt).

## Implications for Jengo
- Because the Lua-side agent must itself be built (tools, auth, deployment) before jengo-agi's
  side has anything real to call, task 1150 was scoped narrowly to just the jengo-agi-side
  plumbing (third `ExecutionMode` value, health-gated like API mode, dormant if unconfigured) —
  it does NOT include building the Lua agent itself, which is separate work only the owner can
  scope (what tools it needs, what "finishing a task" concretely means for it to do). This was
  written into the ticket's Technical notes rather than routed to `needs input`, because the
  jengo-agi-side work is fully specifiable and safe-by-default (inert until configured) on its
  own — unlike a case where NO part of the ask can be scoped without a human decision first.
- Any future ticket proposing a new agent backend should default-check: (a) does the vendor
  actually expose an invokable HTTP endpoint/webhook for an agent it hosts (Lua does), and (b)
  can that agent do file/repo-level work, or does IT ALSO need custom tooling built for it
  first? Don't assume "an AI agent product" implies "a Claude-Code-equivalent coding CLI."

## Actionable Takeaways
- When refining any "add backend/tool X as an agent option" ticket for jengo-agi, start from
  `Services/EmotionChatClient.cs` + the three `Program.cs` health-gate spots as the known-good
  template, and verify the named external tool's actual capability shape via its own docs before
  writing Done-when criteria.

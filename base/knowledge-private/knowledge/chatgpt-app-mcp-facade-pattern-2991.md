---
title: Building a ChatGPT App/Connector as a thin MCP facade over an existing REST API
source: task 2991 (Jengo Cloud Workspace, JengoWork board 31), 2026-09-19
type: pattern
date_integrated: 2026-09-19
tags: [chatgpt, openai, mcp, apps-sdk, approval-gate, jengo-cloud-workspace, streamable-http]
relevance_to_jengo: any future task asking to expose a Jengo system's actions to ChatGPT
  (a plugin/app/connector) — the platform facts here (as of 2026-09) plus the reusable
  facade/auth/approval-gate shape are directly transferable, not jengo-cloud-workspace-specific
---

# ChatGPT Apps are remote MCP servers — build a thin facade, don't reinvent auth

## Core Claims

1. **OpenAI's current ("Apps SDK", rolled out September 2025) app/plugin model for ChatGPT is
   built on the Model Context Protocol (MCP)**, not a bespoke OpenAI format. A "custom
   connector" in ChatGPT is a remote MCP server reached over HTTPS, conventionally at a `/mcp`
   path, using the **Streamable HTTP** transport (JSON-RPC 2.0 over `POST`). A server MAY
   respond with a single `application/json` body for a request that doesn't need streaming —
   an SSE stream is only required for genuinely long-running/multi-message responses. Every
   tool call here (start/stop/status/instruction on a session, list nodes/projects) is fast
   enough to answer synchronously; no SSE was needed.
2. **ChatGPT connector auth supports three modes, chosen per-connector in Settings →
   Connectors → Add custom connector: OAuth 2.1, an API key, or no auth.** OAuth 2.1 (PKCE,
   dynamic client registration or Client ID Metadata Documents) is the right choice for a
   public, multi-tenant product, but requires standing up a real authorization server
   (issuance, refresh, consent UI) — real, non-trivial extra infrastructure. For a single-user
   / internal tool, **API-key auth is a fully legitimate, spec-supported default**, not a
   lesser hack: ChatGPT sends `Authorization: Bearer <key>` on every `/mcp` call, exactly like
   a normal API client.
3. **Enabling a custom connector requires "Developer Mode"** (Settings → Apps → Advanced
   settings), which requires ChatGPT Plus/Pro/Team/Enterprise/Edu — "ChatGPT Work" (Team/
   Enterprise) qualifies. This is a manual, in-account step with no API — an agent cannot do
   this on a human's behalf.
4. **The MCP protocol handshake is small and stable enough to hand-implement without the
   official SDK**: `initialize` (echo back a `protocolVersion` you both support, advertise
   `capabilities: {tools: {}}` and `serverInfo`), `notifications/initialized` (no response —
   any `notifications/*` method is a fire-and-forget notification), `tools/list` (return each
   tool's `name`/`description`/`inputSchema`, a plain JSON Schema object), `tools/call`
   (dispatch by `name`, return `{content: [{type:"text", text}], isError}`). No dependency on
   `@modelcontextprotocol/sdk` was needed or added — matches a codebase's own minimal-deps
   convention (raw `http`, no framework) better than pulling in an SDK for ~150 lines of
   protocol glue.

## Architecture / Mechanism

The reusable shape, independent of which Jengo system is being exposed:

```
ChatGPT (Developer Mode / custom connector)
   │  POST /mcp   Authorization: Bearer <api-key>
   ▼
existing auth/routing front-door  ── new API-key registry: key-hash → identity
   │  (reuse the EXACT SAME identity → resource/permission resolution the
   │   browser/human login path already has — do not invent a second
   │   authorization model just because the transport changed)
   ▼
MCP protocol module (protocol-only: JSON-RPC + tool dispatch, zero HTTP/auth
knowledge, testable in total isolation with a stubbed ctx)
   │
   ├─ read-only tools  → straight proxy to the existing REST API
   └─ dangerous tools  → an approval gate BEFORE the existing REST API call
```

Concretely in `jengo-cloud-workspace` (`portal/lib/mcp.js`, `portal/lib/mcp-clients.js`,
`portal/router.js`'s `handleMcpRequest`): the API-key registry resolves to an email, which
then flows through the router's pre-existing `lookup(email)`/`isAdmin(email)` — the same two
functions the browser's IAM-cookie path already calls. **The MCP layer adds a new way to
arrive at an identity; it does not add a new authorization model.** This is the single most
important design property to replicate: the temptation with a "new client type" is to build a
parallel permission system, and that's exactly the surface area that goes stale/diverges over
time.

## Reusable sub-pattern: extracting a shared "dangerous action" approval gate

`jengo-cloud-workspace`'s `publish-runner.js` already had a vault-`RequiresApproval`-credential
decision-channel pattern (a credential whose VALUE is irrelevant — only its 200/202/403
GET-response status matters, gated behind a human's phone-approval). Task 2991 needed the
exact same three-state decision for entirely different actions (starting an autonomous coding
session, sending it an instruction, provisioning a new tenant) — instead of copying the
`approvalStatus()` function, it was extracted into `portal/lib/approval.js` as a tiny,
side-effect-free, injectable helper (`checkApproval(ref, reason)` / `awaitApproval(ref, reason,
{waitSeconds})`), reused by both the runner (long per-pass budget) and the new interactive
MCP tool calls (short, bounded poll — an interactive ChatGPT call cannot block indefinitely
the way a scheduled batch job can).

**General takeaway for any Jengo system that already has ONE approval-gated action**: the
second, third, Nth dangerous action anywhere in that system should reach for the SAME
decision-channel helper, not a bespoke re-implementation — and it's cheap to extract once two
call sites exist. This is the concrete instance of the "hergebruikt de bestaande
approvals-inbox" principle already stated in `docs/approvals.md`, generalized past its
original single-caller shape.

## A costly self-correction worth generalizing

Mid-task, the initial instinct was: "I don't know the vault's exact `RequiresApproval` field
name, and trial-and-error against a live approval credential risks firing a real phone
notification — leave activating the gate as a documented human step." That turned out to be
wrong: `vault-api-set-requiresapproval-via-full-object-put-3284.md` already existed in this
same knowledge base, with the exact recipe (create, then a full-object PUT with
`requiresApproval: true`), already de-risked by a prior task's own throwaway-credential
verification. **The mistake was writing a "this needs a human because it's undocumented"
scoping decision without first greping `jengo-knowledge-private/knowledge/` for the exact
capability being declared out of reach.** The fix cost one `grep -ril requiresapproval` and
turned a documented-but-unactivated gap into a fully live, verified vault credential within the same session. General rule: before writing "not done here,
[capability] isn't documented/is too risky" into a PR or hand-off, search existing knowledge
for that exact capability first — the search is nearly free, and skipping it produces a false
"this needs a human" claim that a reviewer has no easy way to catch.

## Connections to Existing Knowledge

- `vault-api-set-requiresapproval-via-full-object-put-3284.md` — the exact recipe used to
  activate the gate credential for real in this task; this doc's contribution is the
  higher-level "search before declaring something out of reach" lesson, not a new vault fact.
- `vault-requiresapproval-gating-two-failure-modes-869eu7xbg.md` — the consumer-side handling
  (202/pending) this task's `lib/approval.js` also implements.
- `jengo-cloud-workspace-scoped-repo-cloning-plus-scratch-provisioner-verify-3297.md` and the
  other `jengo-cloud-workspace-*` notes — same repo's established "throwaway local instance,
  never touch the live multi-tenant `C:\jengo-portal` deployment" verification convention,
  followed here for both the unit tests and a real HTTP-level E2E smoke test (real `router.js`
  process + fake backend + fake vault, all on scratch ports).

## Actionable Takeaways

- For any future "expose Jengo system X to ChatGPT" task: it's an MCP server, not a bespoke
  OpenAI integration — reuse this facade shape (protocol module with injectable ctx, identity
  resolution reused from the existing auth path, dangerous actions behind the existing
  approval-gate helper if one exists yet in that repo, or a freshly extracted one if not).
- API-key auth is a legitimate default for an internal/single-user connector; don't over-build
  an OAuth 2.1 authorization server before there's a second, external identity that actually
  needs it.
- Before scoping ANY capability as "too risky/undocumented to do myself, leaving it for a
  human," grep `jengo-knowledge-private/knowledge/` for that exact capability first.

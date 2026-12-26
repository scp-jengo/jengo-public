---
title: Verify a JSON-contract-driven UI change via a seeded throwaway DB + curl, when no browser tool is available
source: task 869ecw8du (whatsappbridge, "Messages page: render media messages properly")
type: pattern
date_integrated: 2026-08-03
tags: [headless-orchestration, verification-gate, sqlite, testing, no-browser]
relevance_to_jengo: third entry in the "no Browser MCP/Playwright in headless --print
  sessions" verification-gate family — a cheaper alternative to a transient Playwright
  install when the change is pure conditional rendering off an API response shape
---

# Verify a JSON-contract-driven UI change via a seeded throwaway DB, no browser needed

## Core Claims

1. Headless `--print` orchestration sessions have no Browser MCP/Playwright tool
   (`ToolSearch` returns zero matches — confirmed repeatedly, see
   [[headless-orchestration-no-browser-mcp-transient-playwright-install]]). The documented
   fallback for real UI verification is a transient local Playwright install inside the
   frontend project. That's the right tool when the thing under test is actual DOM
   behavior (layout, interaction sequencing, CSS).
2. When the frontend change is **pure conditional rendering driven by an API JSON field**
   (e.g. "if `mediaAvailable` is true, render a button; else render disabled text" — no
   layout logic, no interaction sequencing beyond a single click→fetch), a transient
   Playwright install is more setup than the verification needs. A cheaper, equally
   convincing verification: prove the JSON contract is correct end-to-end against a real
   backend, and separately prove the frontend typechecks/builds clean against that same
   contract's TypeScript interface.
3. Concretely (task 869ecw8du): ran the actual ASP.NET app against a **freshly created**
   SQLite DB, registered a real user through `/api/auth/register` + `/api/auth/login` to
   get a real JWT (no mocking of auth), then **directly SQL-inserted** representative rows
   a live WhatsApp session would produce — one text message, one legacy media message
   missing the new `MediaKey` column (mirrors the exact reported bug row), one new media
   message with a key. Then hit the real HTTP endpoints with `curl` + the real JWT and
   confirmed the JSON shape matched what the updated `StoredChat`/`StoredMessage`
   TypeScript interfaces (and the JSX conditionals reading them) expect — including the
   negative-path/error-handling behavior of the new download endpoint (unavailable media →
   404, unreachable-but-keyed media → graceful 502 not a crash, unknown message → 404).
4. This is NOT a substitute for a real browser check when the change touches actual pixel
   rendering, CSS, multi-step interaction, or timing — it's specifically valid when the
   component's logic is `condition ? A : B` off a field the test just proved is correct,
   and a clean `tsc --noEmit` already proves the component compiles against that shape.

## Key Concepts

- **JSON-contract verification**: proving the *data* driving a UI decision is correct,
  as a substitute for pixel-level verification, valid only when the rendering logic
  between data and pixels is trivial and already covered by a type check.
- **Seeded throwaway DB**: point `ConnectionStrings__DefaultConnection` (or the
  ASP.NET Core standard `__`-separated env var override) at a temp SQLite file, let
  `EnsureCreated()` build the real schema, register a throwaway user through the real
  auth endpoints (never fabricate a JWT by hand — the app's actual `Jwt:Key`/`Issuer`/
  `Audience` config must match, and login also proves the auth path itself works), then
  `sqlite3`/`python -c "import sqlite3..."` insert only the domain rows the auth layer
  can't produce for you (a WhatsApp session was never actually paired — insert it
  directly).
- **Windows-specific plumbing**: `dotnet run --no-build` fails if the installed SDK
  doesn't ship the exact target-framework runtime (`net8.0` runtime missing while `9.0`/
  `10.0` are installed, for instance) — use
  `dotnet exec --roll-forward LatestMajor bin/Debug/<tfm>/<Assembly>.dll` instead, which
  the SDK's own runtime resolver handles fine even without the exact matching runtime
  installed. Also: a hardcoded `builder.WebHost.UseUrls("http://localhost:5149")` in
  `Program.cs` (common in ASP.NET Core Development-mode configs) silently overrides
  `--urls` on the command line — check the actual "Now listening on" log line rather than
  assuming the port you passed took effect.

## Implications for Jengo

Add this as a third option alongside the existing two in
`jengo-system-private/CLAUDE.md`'s Browser MCP/Playwright section: before reaching for a
transient Playwright install, ask "is this actually a DOM/interaction verification, or is
it a data-contract verification with trivial rendering logic?" — the latter is provable
with curl + a seeded throwaway DB, which is both cheaper and, because it exercises the
real backend end-to-end (auth, DB, controller logic, the new endpoint's error handling),
often catches more than a Playwright click-through would for a backend-heavy feature.

## Connections to Existing Knowledge

- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] — sibling
  pattern, use when the verification genuinely needs DOM rendering.
- [[signalr-hub-auth-verify-via-negotiate-endpoint-no-browser-needed]] — sibling pattern
  for pure authorization-gate checks (no data contract involved at all).
- [[media-decryption-key-must-be-captured-at-ingest-time]] — the task this pattern was
  extracted from; the seeded-DB technique is what let the fix be verified without a
  live paired WhatsApp session (which doesn't exist in this environment either).

## Actionable Takeaways

- Before defaulting to a transient Playwright install in a headless session, check
  whether the change is trivial-rendering-off-a-verified-contract. If so, seed a
  throwaway DB + curl the real endpoints instead, and say exactly that in the
  ClickUp/PR verification evidence — including that on-screen rendering itself was
  NOT visually confirmed, so a reviewer knows the actual gap.
- Always test the self-heal/migration path (if any) against a DB primed with the OLD
  schema, not just a fresh one — `EnsureCreated()` on a brand-new DB will happily
  include new columns via the current entity model, silently hiding a broken
  `ALTER TABLE` self-heal statement that only existing production databases would hit.

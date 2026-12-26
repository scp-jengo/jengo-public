---
title: Wave (board 76) structured logging 3993 - a pino worker transport with 2+ targets silently drops every line once levels are words, and Fastify's default request log prints the OIDC code
source: JengoWork task 3993 refinement (Wave, board 76), 2026-09-23; scratch probes in C:/tmp/t3993 (fastify 5.12.5, pino 10.3.1, pino-roll 4.0.0)
type: discovery
date_integrated: 2026-09-23
tags: [wave, board-76, logging, pino, fastify, pino-roll, redaction, oidc, refinement]
relevance_to_jengo: Any Node/Fastify service Jengo builds that wants the "requestId, timestamp, service, level (word), message" log shape plus a rotated file will hit the same silent-drop trap; and every OIDC-callback service leaks its one-time code through the default request line.
---

# Wave 3993: pino logging shape, the silent-drop trap, and what the default log leaks

**Task:** 3993 "[P2] Structured logging with trade tracing" (backlog refinement, 2026-09-23). Three-line seed ticket (pino or winston; requestId/timestamp/service/level/message/metadata; log signals, orders, AI calls, errors; file + optionally Supabase). Retitled, refined, value 5 -> 8, effort 3 -> 5, intent_confidence 70, moved to `refined`.

## What the live backend already does (read from `scp/develop`, not the stale local tree)

- Fastify 5 with `logger: { level: NODE_ENV === "production" ? "warn" : "info" }`. Fastify's logger IS pino, so "pino or winston" is already answered.
- Output is stdout only. NSSM redirects it to `wave-backend.log` (10 MB rotate). No app-level file, no `service` field, numeric levels, epoch `time`, `reqId` is a per-process counter (`req-1`, resets on every restart, ignores an incoming `X-Request-Id`).
- Production level `warn` hides `req.log.info({ email }, "IAM login")`.
- There are no signals executor, orders or AI calls in the backend yet (3982, 3994, 3986 own those), so "log all trade signals, order executions, AI calls" cannot be wired now. The ticket was scoped to the logger + typed event helpers + tests; consumers call the helpers as they land.

## Trap 1 (verified by a 6-variant matrix): a worker transport with 2+ targets + word levels = empty file, no error

`pino.transport({ targets: [{ target: "pino-roll", ... }, { target: "pino/file", options: { destination: 1 } }] })` combined with `formatters: { level: (l) => ({ level: l }) }` (the ticket wants the level as a word) produced an EMPTY rotated file and no stdout, with no exception. Isolation matrix (3 lines logged, file read after 2.5 s):

| targets | word levels | per-target `level` | lines in file |
|---|---|---|---|
| 2 | no | info | 3 |
| 2 | yes | info | 0 |
| 2 | yes | none | 0 |
| 1 | yes | info | 3 (direct) / 2 (via Fastify) |
| 1 | no | none | 3 |

So the trigger is "two or more targets AND word levels"; per-target `level` is irrelevant and one target is fine. Likely the multi-target worker routes by the numeric `level` in each JSON line (mechanism inferred, not read from source). **Correction history:** my first reading blamed the per-target `level` filter, and the spec's Technical notes said so; a re-test falsified that and a corrective comment was posted on 3993. Lesson: an empty-output probe proves "something dropped", not "what"; change one variable at a time before writing "verified" into a spec.

**Working shape (verified, `probe4.mjs`):** in-process `pino.multistream([{ stream: await roll({ file, frequency: "daily", size: "10m", dateFormat: "yyyy-MM-dd", extension: ".log", mkdir: true, limit: { count: 14 }, sync: true }) }, { stream: process.stdout }])` passed as the second argument to `pino(opts, stream)`, with `formatters.level`, `timestamp: () => ',"timestamp":"' + new Date().toISOString() + '"'`, `messageKey: "message"`, `base: { service }`, and `Fastify({ loggerInstance })`. Produces exactly `{"level":"info","timestamp":...,"service":"wave-backend","requestId":"abc-123",...,"message":"incoming request"}` on stdout and in `wave.2026-09-23.1.log`. `genReqId` reading `x-request-id` works.

Fastify 5.12 prints `FSTDEP024`: top-level `requestIdLogLabel` is deprecated (use `logController`). Check the current option name when implementing.

## Trap 2 (verified): the default request log prints the one-time OIDC `code`

Default Fastify `req` serializer logs `url` including the query string: `"url":"/api/v1/auth/callback?code=SECRETCODE123&state=abc"`. Raising the log level to `info` would start writing it into the logs. The code is single-use and PKCE-bound (low risk) but the spec makes "sign-in codes/tokens never appear" a Done-when, tested with a marker value. Pino `redact` with `censor: "[Redacted]"` covers `apiKey`, `apiSecret`, `*.apiSecret`, headers; verified a marker secret does not survive in the line.

## Boundary decisions worth keeping

- This log is diagnostic. 3994 owns the write-ahead JSONL order log (source of truth, must survive restarts, written BEFORE the exchange call); 3996 "every decision is logged with its reason" is a caller of these helpers. Do not let the trace log become the order store.
- Supabase shipping dropped: README says no Supabase in the rebuild, SQLite planned via 3971. A DB sink is a later sink, not this ticket.
- Field layout: extra fields flat next to the base fields (greppable with jq), not nested under one `metadata` key. Inferred, not confirmed (listed as an open point in the ticket comment).
- AI-call events carry model, tokens, latency, outcome; never prompt/response text (may contain account data).
- Description landed at 2449/2485 chars; it took four trim passes from 2821. Build the description in a script that asserts the cap BEFORE the PUT (already the skill's advice; it held).

## Cross-links

[[wave-board76-order-execution-3994-custody-gap-lands-here-interface-lacks-getorder-and-binance-algo-endpoint]] (order log ownership), [[wave-board76-risk-manager-3996-gate-at-execution-entry-reduce-only-exemption-and-defaults]] (decision logging caller), [[wave-board76-local-checkout-is-pre-rebuild-snapshot-metrics-refinement-3984]] (why to read `scp/develop`).

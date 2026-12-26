---
title: Assistant Gateway - v1 protocol contract (task 4197): finished from a WIP the unstick-sweep called a stub, moved onto the shared pipeline
source: task 4197 (<github-org>/jengo-assistant-gateway PR #4)
type: framework
date_integrated: 2026-10-13
tags: [jengo-assistant-gateway, protocol, openapi, adapter, unstick-sweep, abandoned-wip, merge]
relevance_to_jengo: How the gateway's public request/response contract is shaped (so 5122, 4204, 4205, 4207, 4211 and 5469 can build on it), and how a task that looks untouched can hold a finished implementation.
---

## What the contract is

`POST /api/v1/assistant/message` (docs/protocol/assistant-v1.md in the repo, OpenAPI at `/openapi/assistant-v1.json`, checked in as
`docs/protocol/assistant-v1.openapi.json`). Rules that are decisions, not derivable from reading one file:

- The bearer token is the identity. `identity.subject` / `identity.deviceId` are only references and a mismatch is a 403 `identity_mismatch`;
  `tenantId` must equal the token's tenant (same rule as the pipeline, `AssistantController.TenantMatches`).
- Validation is hand-written (`RequestValidator`, pure) and run in an action filter at order -3000, before MVC's own model-state 400. The
  DataAnnotations on the DTOs exist only to publish constraints in OpenAPI; `SuppressChildValidationMetadataProvider` stops MVC enforcing them.
  Tests probe every published `maxLength` / `maxProperties` on the live endpoint, so the document cannot lie.
- Audio input needs `input.audio.transcript` until the gateway has speech-to-text (task 5127): `422 audio_transcript_required`. This was an
  inferred call, not a confirmed one.
- Failures are `application/problem+json` with a stable `code`; 401 stays body-less (the JWT middleware answers it before any filter).
- Streaming is only a marker (`stream.id/sequence/final/kind`) enforced by `ResponseValidator`; no transport (task 4209).
- An adapter is two pure functions (`IChannelAdapter<TIn, TOut>`); `AndroidVoiceAdapter` is the reference and is driven through the real endpoint
  in `ChannelAdapterTests`. The Alexa adapter (5120) predates the contract and still builds the internal turn by hand: follow-up task 5469.

## The trap: a "stub" PR with a finished worktree behind it

The 2026-10-13 unstick-sweep comment said the agent run ended "without real code: draft PR #4 is a stub (1 file, 5 lines)". True for the PR, false
for the task: `<jengo-root>-assistant-gateway-4197` held ~3,600 lines uncommitted (Protocol layer, v1 controller, OpenAPI, five test files,
spec), last written 2026-10-09 15:17, i.e. a session that died right after finishing the docs and before running anything. The sweep looks at the
PR and the comments, never at the worktree. The existing step-4b recipe worked: `git status` twice (same 14 entries, no file newer than 3 days,
no build process), checkpoint-commit, merge develop, rebuild, then verify the whole thing as if it were someone else's code (mutation checks).

## Merging onto a develop that refactored the entry point

Between the WIP and now, develop had moved the body of `AssistantController.Message` into `Services/AssistantMessagePipeline` (task 5120, shared with
Alexa). The whole file conflicted. Resolution that kept both: take develop's controller verbatim, add only the `partial` keyword, and rewrite the
v1 action (in `AssistantController.V1.cs`, a second partial) to call `pipeline.RunAsync(who, RequestMapper.ToTurn(...), bearer, ct)` instead of
calling the old `Message` method. The v1 action therefore decides nothing the pipeline decides. Primary-constructor parameters of the main part
(`identities`, `pipeline`, `sessions`, `audit`) are in scope in the second partial. `GenerateDocumentationFile` (needed so the OpenAPI document carries
the XML summaries) adds CS1573 noise on files nobody touched: silenced in `NoWarn`.

## Live-run recipe

Real app on loopback without IAM: `Database__Path=<temp>`, `ASPNETCORE_ENVIRONMENT=Production`, `dotnet JengoAssistantGateway.dll --urls http://<ip-address>:<port>`
started with `Start-Process -PassThru` so the PID is known and only that PID is stopped. Checks that need no token: the served OpenAPI document equals the
checked-in copy, the internal document `/openapi/v1.json` is 404 in Production, the v1 route answers 401 with `WWW-Authenticate: Bearer`.
Authenticated flows are covered only by the in-process test host (real auth pipeline, stub AGI), not by a live IAM token.

## Related

[[gateway-alexa-adapter-5120-verification-order-and-test-pki]] (the pipeline this builds on), [[gateway-device-token-is-bearer-jwt-forwarded-to-lango-and-shared-cache-key-5195]],
[[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]] (the `todo -> review` 403 and the comment-after-busy 422 hit again here).

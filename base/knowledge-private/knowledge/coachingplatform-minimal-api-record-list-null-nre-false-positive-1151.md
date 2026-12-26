---
title: coachingplatform minimal-API record with non-nullable List<T> deserializes to null on a missing JSON field, throwing an NRE unrelated to the reviewed diff
source: JengoWork task 1151 (Coaching Platform board 8, <github-org>/coachingplatform), PR #36 review
type: gotcha
date_integrated: 2026-09-02
tags: [coachingplatform, jengowork-board8, minimal-api, system-text-json, false-positive, live-verification, kennisbank-retrieval]
relevance_to_jengo: any board-8 review session live-testing a Coach.Api minimal-API POST endpoint whose request record has a non-nullable `List<T>`/reference-type parameter — a hand-written curl payload that omits that field looks exactly like a PR regression (500, NullReferenceException) but is a pre-existing gap in the endpoint's own model, unrelated to the diff under review.
---

# coachingplatform: minimal-API record non-nullable List<T> deserializes to null on missing JSON field

## Core Claim

ASP.NET Core minimal-API JSON body binding (`System.Text.Json` defaults, no
`JsonSerializerOptions.RespectNullableAnnotations` or NRT-enforcement configured) does **not**
reject a request body that omits a property declared non-nullable in a C# record — the property
just deserializes to `null`, exactly as if it were declared nullable. A handler that trusts the
non-nullable annotation and does `foreach (var x in v.SomeList)` (or any other member access with
no null-check) throws a `NullReferenceException` — a real HTTP 500 — the moment a caller omits
that one field, with the stack trace pointing at the handler's own body, not at the request model.

## Evidence

Reviewing PR #36 (task 1151, wiring 5 endpoints to `KennisRetrievalService.Zoek()`), live-testing
`POST /api/deelnemers/{id}/plan/coach-chat` with a payload of
`{"nieuwBericht":"...","huidigPlan":[]}` (no `"berichten"` key) returned HTTP 500:

```
System.NullReferenceException: Object reference not set to an instance of an object.
   at Coach.Api.Endpoints.DeelnemerEndpoints.<>c.<<MapDeelnemers>b__0_20>d.MoveNext()
   in DeelnemerEndpoints.cs:line 252
```

Line 252 is `foreach (var b in v.Berichten) berichten.Add((b.Rol, b.Inhoud));` — `v.Berichten` is
declared `List<PlanCoachBerichtDto> Berichten` (non-nullable) in
`public record PlanCoachChatVerzoek(List<PlanWeek>? HuidigPlan, List<PlanCoachBerichtDto> Berichten, string NieuwBericht)`,
but line 252 is nowhere near the PR's own diff (which only touched lines 236-237, adding the
`retrieval.Zoek("trainingen", v.NieuwBericht)` call). Re-running the exact same request with
`"berichten":[]` added returned 200 immediately. This confirmed the 500 was a pre-existing gap in
the endpoint's own request-model handling — never exercised by the PR's own unit tests, and never
hit through the real frontend (which always sends `berichten` since it's the chat transcript being
appended to) — not a regression introduced by this PR.

## Why this matters

A reviewer following the VERIFICATION GATE's "live check: hit the endpoint, confirm 200" step can
hand-write a curl payload from reading the record's property names, without realizing C#'s
non-nullable reference type annotations (`List<T>` vs `List<T>?`) are a compile-time-only
convention here — nothing enforces them at the JSON deserialization boundary in this codebase. A
500 from a manually-crafted request can therefore be a test-harness artifact, not proof the PR is
broken. Concluding "CHANGES REQUESTED, 500 error" from this without checking WHICH line threw
(and whether that line falls inside the diff) would have wrongly bounced a correct, well-tested PR
back to `todo`.

## Implications for Jengo

Before treating a live 500 during PR review as a regression: read the exception's own stack trace
line number against the PR's diff hunks. If the throwing line is untouched by the diff, this is
either (a) a pre-existing gap unrelated to the review, exactly like this case — retry with a
complete payload and move on — or (b) if genuinely blocking and in-scope for the task's own AC, a
separate, disclosable follow-up finding, not a same-PR blocker. Either way, don't let a
hand-written curl payload's own incompleteness masquerade as the PR's fault. This generalizes
beyond coachingplatform: any minimal-API/record-based endpoint in a .NET repo reviewed this way
carries the same trap — non-nullable annotations are not runtime validation unless the project has
explicitly configured NRT-aware JSON options (check `Program.cs`'s `AddJsonOptions`/
`ConfigureHttpJsonOptions` calls before assuming otherwise).

## Live-verification recipe used (reusable for future kennisbank-retrieval tasks in this repo)

For any task touching `KennisRetrievalService.Zoek()` call sites in Coach.Api:
1. `dotnet build`/`dotnet test` the two projects independently (`Coach.Tests`, and `RagBench` via
   `dotnet run` — it's a console app, not an xunit project, `dotnet test` on it silently no-ops).
2. Run the API from a clean worktree (`ASPNETCORE_ENVIRONMENT=Development dotnet run`), which
   auto-seeds the `edino` demo tenant (`POST /api/auth/login` with
   `{"gebruikersnaam":"edino","wachtwoord":"[see vault]","tenant":"edino"}` for a coach JWT).
   The `edino` tenant seeds users/plans but **zero** `KennisDocumenten` — retrieval short-circuits
   to `("", [])` immediately until you upload at least one doc:
   `POST /api/kennisbank/upload` (multipart `bestand=@file.txt`, coach JWT) — defaults
   `GebruikChat`/`GebruikTrainingen`/`GebruikMotivationals` all `true`.
3. Hit each endpoint under review, then grep the server's own EF Core command log for
   `WHERE "k"."GebruikTrainingen"` / `GebruikMotivationals` / `GebruikChat` immediately followed
   by a `KennisEmbeddings` lookup — this proves `Zoek(doel, ...)` ran with the correct `doel`
   filter per endpoint, independent of whatever the LLM response says (dev has no OpenAI key, so
   every endpoint returns the `GeenLlm` fallback text regardless of whether retrieval worked).
4. Kill the dev server by its exact PID (`Get-NetTCPConnection -LocalPort <port>` →
   `Get-CimInstance Win32_Process -Filter "ProcessId=$pid"` to confirm it's the review's own
   `Coach.Api.exe`, not another concurrent worktree's server, before `Stop-Process`).

## Connections

[[coachingplatform-public-endpoint-curl-verification-needs-x-tenant-header]],
[[coachingplatform-branch-topology-and-circular-duplicate-resolution-390-424]]

---
name: coachingplatform-minimal-api-gate-extract-static-helper-no-webapplicationfactory-2980
description: coachingplatform's Coach.Tests has no WebApplicationFactory/TestServer anywhere — to unit-test a new gate condition inside a minimal-API inline lambda, extract it into a small public static helper on the Endpoints class instead
metadata:
  type: project
---

## Fact
`backend/Coach.Tests` (coachingplatform repo) has zero `WebApplicationFactory`/`TestServer`-based
integration tests — grep confirmed on task 2980. All 150+ existing tests are either (a) pure
static-function unit tests, (b) EF Core in-memory-DB service tests, or (c) endpoint-metadata
reflection tests that inspect `RouteEndpoint`/`AuthorizationPolicy` without invoking the request
delegate (see `CursusLesAudioPipelineTests.GeneratieEndpoint_IsCoachOnly_...`). The codebase's own
established way to make minimal-API inline-lambda logic testable is precedent set by
`CursusEndpoints.SaneerLesAudio`/`SaneerHtml`: pull the interesting logic out into a `public
static` method on the `*Endpoints` class, call it from the lambda, and unit-test the static method
directly — no HTTP layer needed.

## Why
Task 2980 needed to add a `TaalToegangHulp.Beschikbaar` language-availability gate (course +
lesson, enrolled-participant exception) to `CursusAudioEndpoints.cs`'s audio-clip GET handler,
mirroring an identical inline check already in `CursusEndpoints.cs`'s lesson-detail GET. The
reference implementation itself is untested at the endpoint level (only the underlying
`TaalToegangHulp.Beschikbaar` pure function has direct unit tests, via `TaalToegangHulpTests.cs`).
Building a real HTTP-level test for the new gate would have required scaffolding this repo doesn't
have (WebApplicationFactory, `HttpContext.User` claims, EF in-memory DB seeded with a course +
lesson + enrollment row, and — for the "keeps access" positive case — an actual audio file on disk
so the flow doesn't 404 later for an unrelated reason). Extracting a `TaalBeschikbaarVoorAfspelen(instellingen,
cursus, les, taal, ingeschreven)` static helper let the gate get real, fast, isolated unit coverage
(5 tests, <1s) while the production code path calls that same helper verbatim — so the tests prove
the gate's logic without needing to also prove the HTTP plumbing around it.

## How to apply
When a task asks to add a new authorization/visibility gate condition to a minimal-API endpoint in
this repo (coachingplatform), don't reach for HTTP-level test scaffolding by default — check first
whether the gate's condition can be expressed as a small, pure `public static` predicate on the
relevant `*Endpoints` class (inputs: whatever entities/strings the condition needs, output: bool or
an early-return decision), call it from the lambda, and unit-test the predicate directly. This
mirrors `SaneerLesAudio`/`SaneerHtml` and is the path of least resistance given the test project's
existing shape. If a task later asks for genuine HTTP-level integration tests across this repo, that
is a bigger, separate infrastructure task (introducing `WebApplicationFactory` for the first time),
not something to bootstrap ad hoc inside a single small gate-addition task.

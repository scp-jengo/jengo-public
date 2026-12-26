---
title: TaskManager score gate (task 1569) turns a failed test item-creation into a confusing 404, not a visible 422
source: task 3397 (Audit log page missing normal edits/moves)
type: pattern
date_integrated: 2026-09-15
tags: [taskmanager, testing, score-gate, system-text-json, xunit]
relevance_to_jengo: any future TaskManager/JengoWork session writing an integration test that creates a WorkItem via POST /api/items
---

# TaskManager score gate masks item-creation failure as a downstream 404

## Core Claims
1. TaskManager's develop branch (since task 1569) blocks `POST /api/items` from creating a
   task directly in an `InProgress`/`Review`/`Testing`/`Refinement`-kind lane (e.g. the
   default-template `todo` lane) unless `value`/`effort`/`intentConfidence` (and, depending
   on target kind, `implementationConfidence`/`reviewConfidence`) are supplied in the same
   request (`VerifyGateService.CheckScores`, Gate 0/1/2/3).
2. Several OLDER test files in this same repo (`AnalyticsApiTests.cs` prior to task 1569,
   the main-branch copies of `AnalyticsApiTests.cs`/`ItemActivityApiTests.cs` this session
   initially skimmed) create items into `todo` with only a bare `title` — those predate the
   gate and would now fail on develop if run unmodified.
3. When a test blindly copies that old title-only pattern on `develop`, the create call
   returns a 422 gate-violation body — but `System.Text.Json`'s record/constructor-based
   deserialization does NOT throw when the JSON body doesn't match the target record's shape
   (a 422 ProblemDetails-like body has no `id`/`boardId`/etc.). It silently binds every
   missing constructor parameter to its type's default (`int Id` → `0`). `ReadFromJsonAsync
   <ItemDto>()` therefore returns a non-null `ItemDto` with `Id == 0`, no exception anywhere.
4. The test then proceeds to `PUT /api/items/0`, which 404s — a completely different,
   confusing failure that looks like a routing/id problem, not "the create was gated."

## Key Concepts
- **Gate 0/1/2/3** (`VerifyGateService.CheckScores`): value+effort+intentConfidence to leave
  intake into a progress-kind lane; implementationConfidence to enter review; reviewConfidence
  to enter testing. Applies to `Create()` too, not just `Move`/`Transition`.
- **Silent constructor-default JSON deserialization**: System.Text.Json's happy-path
  leniency (missing properties get `default(T)`, not an exception) turns a real API failure
  into a plausible-looking success object.

## Implications for Jengo
When writing/porting a TaskManager integration test that creates a `WorkItem` via the native
`POST /api/items` route, always match the CURRENT test convention (see
`VerifyGateApiTests.cs`'s `CreateItemAsync` helper or `AnalyticsApiTests.cs`'s current
`createResp` call) — pass `value`, `effort`, `intentConfidence`, `implementationConfidence`,
`reviewConfidence` up front, and **always assert `createResp.IsSuccessStatusCode` before
trusting the deserialized DTO**, not just on the final assertion. A 404 several lines later
in a TaskManager test is a strong signal to check the CREATE call's own status code first,
not the endpoint the 404 nominally came from.

## Connections to Existing Knowledge
- `taskmanager-badge-clipped-by-overflow-plus-playwright-header-auth-1526.md` (same repo,
  Playwright dev-bypass conventions)
- General System.Text.Json lesson (not TaskManager-specific): missing-property leniency on
  record-constructor binding is a silent-failure trap for any test asserting on a
  `ReadFromJsonAsync<T>()` result without first checking the response status code.

## Actionable Takeaways
- Before writing a new TaskManager API test that creates an item into any lane past
  backlog/needs-input, grep a recent sibling test (`AnalyticsApiTests.cs`,
  `VerifyGateApiTests.cs`) for its current create-call shape rather than trusting an older
  file's pattern or general repo memory.
- Always assert `IsSuccessStatusCode` immediately after any create/mutate call in a test,
  before using the returned DTO for anything — cheap insurance against this exact class of
  silently-wrong-object bug.

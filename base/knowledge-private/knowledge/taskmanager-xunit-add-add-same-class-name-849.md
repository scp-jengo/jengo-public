---
title: C#/xUnit add/add conflict on a per-controller ApiTests.cs — class-name uniqueness forces a choice the JS pattern doesn't have
source: taskmanager PR #16 (task 849, admin-only board deletion) review session 2026-08-28
type: pattern
date_integrated: 2026-08-28
tags: [merge-conflicts, add-add, xunit, csharp, sibling-prs, test-files, taskmanager]
relevance_to_jengo: Extends add-add-test-file-collision-same-component-split-not-merge-805.md (seo-god/vitest) with the C#-specific corollary. That doc's "split into two files, don't concatenate" default assumes JS test files are independent modules with no naming collision risk. In C#, two files declaring the same class name in the same namespace is CS0101 (a compile error) — the mechanical split doesn't carry over unmodified.
---

# C#/xUnit add/add conflict on `BoardsApiTests.cs` — class-name uniqueness changes the resolution choice

## Core Claim

taskmanager (<github-org>) follows a one-`*ApiTests.cs`-file-per-controller convention (`BoardsApiTests.cs`, `VerifyGateApiTests.cs`, etc.), all sharing `IClassFixture<SwimlaneTemplatesTestFactory>`. Two sibling JengoWork tasks that both touch `BoardsController` (task 472, board active/inactive toggle; task 849, admin-only delete) independently created a **new** `BoardsApiTests.cs` on their own branches — an `add/add` conflict, same shape as `add-add-test-file-collision-same-component-split-not-merge-805.md` describes for vitest.

That doc's resolution — split into two distinctly-named files, don't concatenate into one — is the right DEFAULT instinct, but doesn't transfer to C# unmodified: a JS `*.test.tsx` file is an independent module, so two files can each freely declare their own scoped test suite with no cross-file naming constraint. A C# file just contributes members to a namespace; two files in the same namespace both declaring `public class BoardsApiTests` is `CS0101: The namespace 'TaskManager.Api.Tests' already contains a definition for 'BoardsApiTests'` — a straight compile error, not a runtime hazard like vitest's competing `vi.mock()` calls.

## Two valid resolutions, pick based on helper overlap

1. **Split with a rename** (closest analogue to the JS pattern, lowest-risk default): keep one task's class in the original file/class name, move the other task's `[Fact]` methods into a NEW file with a NEW class name (e.g. `BoardsDeleteApiTests.cs` / `class BoardsDeleteApiTests`), each with its own private helper methods even if that duplicates a couple of lines (`CreateBoardAsync`, `HumanClientAsync`, etc.). Zero semantic judgment required beyond picking a distinct name — purely mechanical, same safety profile as the JS split.
2. **Merge into one class** (what this session did): only when the two sides' overlapping private helpers (same name, e.g. `CreateBoardAsync(HttpClient, string)` vs `CreateBoardAsync(HttpClient, string, bool?)`) are trivially unifiable — here, adding an optional parameter with a default made the superset signature backward-compatible with every existing call site from both branches. This requires an actual read of both signatures and a judgment call ("does the superset preserve both sides' behavior"), then a full local rebuild + test run to confirm (46/46 passed here, 39 pre-existing + 3 task-472 + 4 task-849). Riskier than option 1 if the helpers diverge in anything less trivial than an added optional param — e.g. if one side's helper had a different return type or a genuinely different side effect, forcing a merge would require redesigning one caller, not just picking a superset signature.

**Default to option 1 (split+rename) unless the overlapping helpers are a strict, obviously-safe superset relationship.** Option 2 is what happened here and it worked, but only because the signature delta was minimal and fully verified with a real test run — it is not the mechanically-safe default the JS doc describes.

## Concrete Case (PR #16, task 849, 2026-08-28)

`main` had advanced 9 commits (tasks 469/477/626/627/667/472) since task 849's branch point. `git merge origin/main` produced:
```
CONFLICT (content): Merge conflict in AGENT_PROGRESS.md
CONFLICT (add/add): Merge conflict in TaskManager.Api.Tests/BoardsApiTests.cs
```
(`BoardsController.cs` itself auto-merged cleanly — the two features, admin-gated delete and the IsActive toggle, touch disjoint methods.) Chose option 2: combined usings, wrote one doc comment covering both tasks, kept `CreateBoardAsync(client, name, isActive = null)` (task 472's superset signature — task 849's call sites never pass `isActive` so the default satisfies them unchanged), and kept both classes' full `[Fact]` sets plus both classes' other private helpers (`LanesAsync`/`LaneByNameAsync`/`CreateItemAsync`/`BuildUpload` from 849, `UpdateBoardAsync`/`ListBoardsAsync` from 472). Verified with a full `dotnet test` run post-merge, not just a build.

## Connections to Existing Knowledge

- `add-add-test-file-collision-same-component-split-not-merge-805.md` — the JS/vitest sibling pattern this extends; same trigger shape (`add/add` on a per-component/per-controller test file), different resolution space due to language-level naming constraints.
- `taskmanager-first-backend-integration-test-project.md` — background on this repo's single shared `TaskManager.Api.Tests` project and `IClassFixture` convention that makes cross-task collisions on the same controller's test file likely to recur as more Board-related tasks land.

## Actionable Takeaway

On any C#/xUnit `add/add` conflict on a per-controller `*ApiTests.cs` file from two sibling tasks: don't reach straight for "combine into one file" out of habit. Check whether the two sides' overlapping private helper methods (if any) are a trivial, obviously-safe superset of each other first. If yes, merging into one class is fine (verify with a full test run, not just a build). If no — or if there's no overlap to reconcile at all — split into two distinctly-named files/classes instead; it's the lower-risk, more mechanical choice and it's what the equivalent JS pattern already defaults to.

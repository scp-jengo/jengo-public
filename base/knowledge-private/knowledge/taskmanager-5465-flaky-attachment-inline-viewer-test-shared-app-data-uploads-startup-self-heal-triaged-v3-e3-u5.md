---
title: TaskManager 5465 - flaky attachment inline-viewer test: shared App_Data/uploads plus a startup self-heal that moves files between parallel test factories
source: JengoWork task 5465 (board 3, TaskManager), dispatched as TODO while the task sat in `prioritization backlog`, 2026-10-13
type: discovery
date_integrated: 2026-10-13
tags: [taskmanager, jengowork, prioritization-lane, flaky-test, xunit, webapplicationfactory, attachments, test-isolation, task-4803]
relevance_to_jengo: whoever refines or implements 5465 starts from a named, code-backed root-cause hypothesis instead of re-deriving it; also the general rule for any WebApplicationFactory suite that writes files
---

# TaskManager 5465 - why `Attachments_inlineViewerUrl_keepsBoardAccessRules_customerOfAnotherTenantGets404` flakes

## What the code says (origin/develop 0703fe8, read 2026-10-13, NOT yet reproduced)
- The test (`MultiTenantApiTests.cs:245`) runs on `SwimlaneTemplatesTestFactory`, which sets only the SQLite path and `Auth:DevUser`. It sets neither `Uploads:Root` nor a content root, so `AttachmentsController.UploadsRoot` falls back to `<real content root>/App_Data/uploads`, one folder shared by every parallel test class (about 96 classes use this factory).
- `Program.cs` (~line 2321) has a startup self-heal: when a host starts with a configured `Uploads:Root` that differs from the legacy `App_Data/uploads`, it MOVES every file in the legacy folder into the configured root. `AttachmentsApiTests` starts such factories (`new AttachmentsTestFactory { UploadsRoot = ... }`, lines ~76 and ~159).
- So a parallel `AttachmentsApiTests` factory can move this test's freshly uploaded `shot.png` between the upload and the GET. `Download` then returns `NotFound("File missing on disk")`: a 404 where the own-board attachment must return 200. It looks like a "404 check" failure but is a missing-file symptom.
- The 4803 fix (`IsolatedUploadsTestFactory`, private content root) closed the same hole for `AttachmentUploadsApiTests` only. Its own doc comment names exactly this mechanism ("moves ALL files found there into its own root at startup - out from under whichever other test is mid-upload"). `SwimlaneTemplatesTestFactory` was never given the same treatment.
- Consistent with the evidence in the ticket: passes alone, passes on clean develop, failed once in a full run on the PR #317 merge, passed in the next full run (whether the thief factory starts mid-upload is pure timing).

## Triage outcome
- Scored V3 / E3 / U5 / IC85 and moved `prioritization backlog` -> `prioritized` in one PUT (200, no gate). Value is low (test infrastructure, no product behaviour); urgency 5 because it fires in the daily sprint verification runs; effort 3 because the fix is small and the cost is the Done-when's 5 consecutive green full-suite runs.
- Open design call, written in the ticket comment with a recommendation: give the shared factory a private content root like `IsolatedUploadsTestFactory` (BoardsApiTests asserts the path under `ContentRootPath/App_Data/uploads`, which stays valid) versus stopping the startup self-heal from running in tests.
- Pitfall for the implementer: do NOT "fix" it by setting a per-factory `Uploads:Root` on `SwimlaneTemplatesTestFactory` - that turns it into the thief for every other class still sharing App_Data/uploads.

## Reusable
1. In a WebApplicationFactory suite, any host-startup side effect that touches a shared on-disk folder (migrations of files, cleanup, seeding) is a cross-test race the moment two factories start in parallel. Look for it before blaming fixtures or DB seeding.
2. A flaky-test ticket whose suspicion names "attachment tests share a storage root" can be confirmed or refuted by reading the factory's configuration (does it set `Uploads:Root` / content root?) plus `Program.cs` startup code - no repro needed to score it.
3. Same dispatch-label trap as 5466, 5433, 5388, 5383: the prompt says TODO, the live status says `prioritization backlog`; triage (scores + move to `prioritized`) is the right action and no worktree/PR is created.

## Links
- taskmanager-binary-attachment-upload-ticket-4803-pr262-local-e2e-with-live-fixtures-chatgpt-egress-unverified.md (the earlier isolation fix)
- taskmanager-5466-prioritized-entry-fence-draft-someday-bypass-premise-true-draft-has-no-step-pr327-conflicting.md (first write-up of the lane-dispatch pattern)
- review-flaky-test-single-run-comparison-false-regression.md (why one passing run proves nothing about a flake)

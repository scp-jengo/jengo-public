---
title: jengo-agi task-intake silently guessed a board from an unrelated poller config
source: JengoWork task 3835 (TaskManager board 3), PR <github-org>/jengo-agi#207
type: discovery
date_integrated: 2026-09-23
tags: [jengo-agi, task-routing, config-fallback, board-misfiling, taskintake]
relevance_to_jengo: jengo-agi is the orchestration system itself — a task landing on the wrong board sends a future agent session to the wrong repo, wasting a full dispatch on Step 0 investigation before it even reaches the real work.
---

# jengo-agi task-intake silently guessed a board from an unrelated poller config

## Core Claims
1. `TaskIntakeService.IntakeListId` (jengo-agi) fell back to `ClickUp:ListIds[0]` — the FIRST board in the poller's own configured board list, a setting that exists for a completely different purpose (which boards to poll) — whenever `TaskIntake:ClickUpListId` was empty and a caller of `POST /api/intake/task` supplied no board.
2. This is a "guess wearing a config's clothes": it looks like a deliberate default because it reads from a real, populated config value, but `ClickUp:ListIds[0]` has no relationship to "the board this specific task should land on" — it is just whichever board happens to be listed first, an accident of array ordering.
3. Silent guesses like this are worse than an outright missing-config error: a missing-config error surfaces immediately and loudly (503/400), while a plausible-looking wrong board silently succeeds and only surfaces days later as manual cleanup — exactly the shape of task 3835's own reported bug.
4. All INTERNAL callers of `TaskIntakeService.CreateTaskAsync` (`AutoDeployService`, `SecurityScanService`, `VersionTrackingService`, `BranchReconciliationService`) already passed an explicit `targetListId` — the vulnerable path was only the untrusted HTTP endpoint, which had no per-request field to specify a board at all.

## Key Concepts
- **Silent guess vs. explicit reject:** the fix pattern is always the same once found — remove the fallback entirely and reject with a clear error when no explicit target exists, rather than picking a plausible-but-arbitrary default.
- **Config repurposing:** a fallback chain that reaches into a DIFFERENT feature's config (the poller's list vs. the intake service's list) is a code smell independent of whether it currently causes visible harm — "the one live user avoids it by leaving it unconfigured" (from this task's own diagnosis comment) means the bug is dormant, not absent.

## Architecture / Mechanism
Resolution order after the fix (`TaskIntakeService.CreateTaskAsync`):
1. Explicit internal-caller `targetListId` parameter (unaffected callers, unchanged).
2. The HTTP request's own new `listId` field (`IntakeRequest.ListId`) — added by this fix, lets a caller route explicitly per-call.
3. The deploy-wide `TaskIntake:ClickUpListId` config value — a deliberately-configured default, not a guess, since an admin set it specifically for this purpose.
4. Otherwise: reject with `"No target board specified - supply 'listId' in the request or configure TaskIntake:ClickUpListId. Refusing to guess a board."` — no ClickUp HTTP call is ever made in this case.

## Implications for Jengo
- When auditing ANY `X ?? fallback` or `string.IsNullOrWhiteSpace(a) ? b : a` chain during a "why did this land somewhere unexpected" investigation, check whether the fallback value (`b`) was actually DESIGNED as a default for this exact code path, or is borrowed from an unrelated feature's config that merely happens to be non-null. The borrowed case is the actual bug class, not "insufficient config."
- A follow-up task (JengoWork 3961, same board) was filed per the owner's explicit request to audit the SEPARATE, structurally different question: can an ALREADY-CREATED task later move to the wrong board through a bug (not creation-time routing at all). Do not conflate the two — task 3835/PR#207 only touches task *creation*.

## Connections to Existing Knowledge
- Candidate A (jengo-live-meeting `classifyMeetingBoard`, per-item routing) shipped separately in task 3049 (status `testing` at time of writing) — an unrelated per-meeting vs. per-item classification bug, not a config-fallback bug.
- Candidate C (JengoWork v2 `POST /list/{id}/task` cross-contaminating concurrent requests, task 3065) is a request/response mismatch under concurrency, not a config-fallback bug either — see `jengo-knowledge-private/knowledge/jengowork-task-create-put-concurrent-cross-contamination.md`.

## Actionable Takeaways
- The pattern "silent guess disguised as a populated config fallback" is worth grep-checking for elsewhere in jengo-agi's other intake-style services (`TestResultsService`, `JengoWorkMonitor`) if a similar misrouting report surfaces there.

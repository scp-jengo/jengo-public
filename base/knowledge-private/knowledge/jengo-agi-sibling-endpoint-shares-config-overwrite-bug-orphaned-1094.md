---
title: Sibling /api/max-concurrent endpoint shares the just-fixed config-overwrite bug, but is dead code
source: JengoWork task 1094 (review session, jengo-agi PR #132)
type: pattern
date_integrated: 2026-08-31
tags: [code-review, jengo-agi, configuration, orphaned-endpoint, sibling-save-path]
relevance_to_jengo: jengo-agi is Jengo's own orchestration host — a config-clobbering bug here breaks
  the fleet directly (this is the exact incident class task 1094 was filed for). The review checklist
  already has patterns for "sibling save path shares unfixed bug" and "task-named touchpoint is an
  orphaned endpoint" separately; this session found a case that is BOTH at once.
---

# Sibling /api/max-concurrent endpoint shares the just-fixed config-overwrite bug, but is dead code

## Core Claims

1. Task 1094 fixed `POST /api/configuration` (jengo-agi Program.cs) to merge a posted partial
   config into the existing `configuration.json` instead of overwriting the file verbatim — the
   root cause of a 2026-08-31 incident where a dashboard save dropped `jengoRoot` and
   `jengoWorkWorkerEnabled`, taking down agent dispatch and the JengoWork worker.
2. A second, pre-existing endpoint in the same file — `POST /api/max-concurrent` — has the
   textually different but functionally identical bug: it reconstructs `configuration.json` from
   scratch, explicitly whitelisting only `boards` and `statuses` to carry forward, then writes
   `maxConcurrent`. Every other key (`jengoRoot`, `jengoWorkWorkerEnabled`, `cliModel`, `apiModel`,
   `clickUpApiKey`, `githubToken`, `executionMode`, ...) is silently dropped on every call.
3. Repo-wide grep (`wwwroot/*.html`, GitHub code search) found **zero callers** of
   `/api/max-concurrent` anywhere in the shipped dashboard or the rest of the repo. The dashboard's
   `maxConcurrent` `<input>` field (`index.html:688`) posts through `saveCfg()` → `POST
   /api/configuration` (the just-fixed endpoint) instead, via `@change="saveCfg"`.
4. Because the endpoint is unreachable from any live caller, it does not contribute to the actual
   incident and is NOT a merge blocker for task 1094's PR — but it is real, load-bearing landmine
   code that will reproduce the identical incident the instant anything (a future UI control, a
   script, an external caller) starts hitting it.

## Key Concepts

- **Sibling-save-path bug reuse without a sibling caller:** the established
  `SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG` review check (see the review-protocol doc for task
  869eed1d8) assumes the sibling save path IS reachable and therefore in-scope to flag as
  CHANGES REQUESTED. This case is the orphaned variant: the sibling path shares the bug, but per
  the separate `TASK-NAMED-TOUCHPOINT-IS-ORPHANED-ENDPOINT` check (task 869efh21k), it has zero
  live callers — so the task's own Done-when criteria are already fully satisfied without touching
  it.
- **Proportionality call:** flag as a named follow-up in the merge comment, not a blocker. This
  matches the ORTHOGONAL-DEFERRED-DECISION / MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED proportionality
  pattern already established elsewhere in the review protocol — a real gap that doesn't block a
  correct, fully-tested PR whose own acceptance criteria don't require touching it.

## Implications for Jengo

- When reviewing ANY jengo-agi config-write endpoint fix, grep `Program.cs` for every other
  `File.WriteAllTextAsync(configPath, ...)` site (there are several: `/api/model`,
  `/api/max-concurrent`, `/api/configuration`, `/api/configuration/clickup-key`,
  `/api/configuration/github-token`) — not just the one the task names. `/api/model` already does
  a correct read-merge-write; `/api/max-concurrent` does not.
- Before flagging an orphaned endpoint's shared bug as a blocker, always do the two-step check:
  (1) confirm zero live callers (grep `wwwroot/*.html` + `gh api search/code`), (2) confirm the
  task's own Done-when/test criteria don't reference that endpoint. Both true → follow-up note,
  not CHANGES REQUESTED.
- If `/api/max-concurrent` is ever wired up by a future PR (e.g. a keyboard-only or API-driven
  maxConcurrent control), that PR must fix this at the same time — its own diff would newly make
  the endpoint reachable, matching the `NEW-STATE-EXPOSES-LATENT-UNTOUCHED-CODE-PATH`/
  `STATE-ENABLING CHECK` pattern (task 869e9a954): code that was safe only because a path was
  unreachable becomes live the moment something makes it reachable.

## Connections to Existing Knowledge

- `jengo-agi-config-save-verbatim-overwrite-1094.md` (this task's own root-cause note, if one
  exists from the implementer's session)
- Review protocol checks: `TASK-NAMED-TOUCHPOINT-IS-ORPHANED-ENDPOINT` (task 869efh21k) and
  `SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG` (task 869eed1d8) — this is the intersection of both.

## Actionable Takeaways

- A future task to fix `/api/max-concurrent`'s reconstruction (mirror the `ConfigurationMerger`
  fix task 1094 shipped in PR #132) is cheap and worth filing even though nothing calls it today —
  cleaning up landmine code before something steps on it is strictly cheaper than waiting for the
  next incident.

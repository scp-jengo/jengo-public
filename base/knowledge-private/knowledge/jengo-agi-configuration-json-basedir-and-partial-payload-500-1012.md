---
title: jengo-agi configuration.json lives in AppContext.BaseDirectory, and POST /api/configuration 500s on a partial payload
source: task 1012 (JengoWork board 1), PR #126 review — health-gate emotion-chat execution mode
type: discovery
date_integrated: 2026-08-30
tags: [jengo-agi, verification, configuration, gotcha]
relevance_to_jengo: jengo-agi is reviewed and verified from within Jengo's own orchestration sessions constantly — a false-alarm 500 on this exact endpoint during a live review would otherwise look like a bug in whatever PR is under test.
---

# jengo-agi configuration.json path + POST /api/configuration payload shape

## Core Claims

1. `AgentCoordinator`'s startup factory (`Program.cs`) reads persisted settings (maxConcurrent,
   cliModel, apiModel, executionMode) from `Path.Combine(AppContext.BaseDirectory,
   "configuration.json")` — i.e. the **build output directory**
   (`bin/Debug/net9.0-windows/configuration.json`), never the project/worktree root. Writing a
   test `configuration.json` at the worktree root to simulate a persisted setting for a live
   startup test silently does nothing (the file is never found, defaults apply, no error).
2. `POST /api/configuration`'s handler (`Program.cs`, "Configuration API endpoints" section) does
   `config.GetProperty("boards").EnumerateArray()...` with **no `TryGetProperty` guard** on
   `boards` (or several other fields it reads unconditionally further down). A partial/minimal
   JSON body — e.g. `{"executionMode":"api","maxConcurrent":3}`, which is what you'd naturally
   send to test just the execution-mode gate in isolation — throws an unhandled
   `KeyNotFoundException` from `JsonElement.GetProperty`, surfaced to the caller as a bare
   `500` with an empty body. This is **pre-existing behavior**, unrelated to whatever PR is
   under review; the real frontend always sends the whole `cfg` object
   (`JSON.parse(JSON.stringify(cfg.value))`), so it never hits this in production.

## Implications for Jengo

When live-verifying any change that touches `POST /api/configuration` (or when testing a
startup-restore code path against a hand-written `configuration.json`):
- Write the test `configuration.json` into `bin/<Config>/<tfm>/configuration.json`, not the
  worktree root.
- Always send a **realistic full payload** to `POST /api/configuration`
  (`{"boards":[],"statuses":["BACKLOG","TODO","REVIEW"],"maxConcurrent":3,"executionMode":"...",
  "cliModel":"sonnet","apiModel":"gpt-4o","clickUpListTemplateId":""}`), not a minimal
  single-field body — a 500 from a minimal body is a test-harness artifact, not evidence of a
  regression in the diff being reviewed. Confirm this by checking whether the same
  `GetProperty("boards")` call exists unchanged on `develop` before flagging it as a PR defect.

## Connections to Existing Knowledge

- `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` — the general pattern
  for verifying jengo-agi changes without risking duplicate dispatch on the live orchestrator.
  This note adds two concrete pitfalls for the specific case of booting the **real app** in an
  isolated worktree (rather than a scratch Kestrel harness) with `ClickUp:ApiKey`/
  `JengoWork:ApiKey` blanked and `Vault:Enabled`/`SelfDeploy:Enabled`/`DailySummary:Enabled` set
  to `false` via env vars — safe (no live polling fires with an empty key), but the config-file
  path and payload-shape gotchas above still apply and can be mistaken for new bugs.

## Actionable Takeaways

- Before flagging a 500 on `/api/configuration` (or a "startup restore didn't apply") as a
  finding, check these two things first.

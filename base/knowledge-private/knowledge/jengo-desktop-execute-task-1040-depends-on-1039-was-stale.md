---
title: Task 1040's own "Depends on task 1039" line was factually wrong - infra already shipped
source: JengoWork task 1040 refinement (board 11, Jengo Desktop), 2026-08-30
type: pattern
date_integrated: 2026-08-30
tags: [jengo-agi, jengo-desktop, clickup-refinement, dev-identities, dependency-check]
relevance_to_jengo: extends the "verify shipped infra before speccing as new work" pattern already
  found for this same cluster (see connections) to the specific case of a ticket's own Depends-on line
---

## What happened

Task 1040 ("[dev-identities] Execute-task command: run local Claude Code and produce a PR", jengo-desktop)
stated `**Depends on:** task 1039 (heartbeat command processing)`. Both tasks were drafted in the same
batch, before task 686 (jengo-desktop) shipped and merged the actual heartbeat command-dispatch
plumbing.

Reading `NodeAgentService.cs` at `origin/main` (fetched fresh) showed `DispatchCommandAsync` already
has a working `switch` over command types, with a real, tested `case "scaffold"` (clone/update repo,
run a script, report `CommandResultDto`) and no-op logging stubs for `diagnose`/`reconcile`/`repair`/
`update`. Task 1039's actual remaining scope is giving those four no-op cases real bodies - code that
shares nothing with a new `execute-task` case, which only needs to be *added* to the same already-
working switch, mirroring the `scaffold` case exactly.

So 1040 does not need 1039 to land first. The stated dependency was true at ticket-drafting time
(before 686) and became false the moment 686 merged, but nobody updated the ticket text.

## Why this matters for refinement

The refinement skill's "HARD PREDECESSORS" instruction (see
`refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md`) assumes a cited
predecessor's claim is accurate and just needs to be *carried forward* into the refined spec. That
assumption can itself be false - a `Depends on: task N` line is exactly as fabricable/stale as any
other factual claim in a ticket (cf. the migration/backfill false-premise checks, pitfall #101-103 in
`clickup-refinement.md`), just phrased as a dependency instead of a feature claim. Before writing a
`HARD PREDECESSORS` line into a refined spec, check whether the cited predecessor's own subject
matter (not just its ticket status) actually gates the current ticket's implementation - read the
code the predecessor would touch, not just its ClickUp/JengoWork status.

## Resolution applied

Refined 1040 without a hard-predecessor gate: description now states plainly that "Depends on 1039"
doesn't hold, names task 686 (merged) as the real enabling work, and scopes Done-when around adding
one new `case` to the existing switch plus a matching allowlist entry in jengo-agi's
`Program.cs` (~line 1634, confirmed via Explore agent against `origin/develop`) and a small
`CommandResults`-rendering gap on the Nodes dashboard.

## Connections / reuse

- `jengo-agi-dev-identities-cluster-design-doc-missing-1043.md` - same cluster, missing DESIGN.md
- `jengo-agi-node-registry-heartbeat-command-channel-already-wired-1045` (insights.jsonl) - the
  broader "transport layer already live" finding this is one concrete instance of
- When refining the remaining siblings (1039 itself, 1041, 1044, 1046), re-check every "Depends on"
  line the same way - this batch was drafted before 686 shipped, so more of them may be stale too.

## Update 2026-08-31 - second confirmed instance (task 1042)

Task 1042 ("[dev-identities] Local browser connections: per-site Chromium profiles with one-time
human authorization") carried the identical `**Depends on:** task 1039 (command channel)` line.
Same verdict on re-investigation: the feature (per-connection persistent Chromium profile,
local-only onboarding UI, consent via the existing but unused `ConsentGrant.cs` `BrowserContext`
category) never touches the heartbeat command-dispatch loop at all - it has zero server round-trip.
Refined with the dependency struck and named as stale in Technical Notes, moved straight to
`refined` (no `needs input` detour). Two-for-two on this batch now; treat "Depends on 1039" as
presumptively stale on any remaining sibling until checked against real code, not just as "worth
rechecking."

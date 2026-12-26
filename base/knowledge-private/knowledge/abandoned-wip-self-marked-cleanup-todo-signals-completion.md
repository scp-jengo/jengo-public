---
title: A leftover "TEMP/DEBUG — remove before commit" marker in an abandoned WIP worktree is a strong completion signal, not a red flag
type: pattern
date_integrated: 2026-08-22
tags: [worktree, abandoned-wip, verification, review, dotnet]
relevance_to_jengo: refines the existing ABANDONED-WIP-NO-PR VARIANT step-0 protocol (jengo-agi TODO-task prompt) with a concrete, cheap signal for how far along an abandoned worktree actually got
---

# Abandoned WIP with a self-marked cleanup TODO is further along than it looks

## Core Claims

1. When step 0's structural cross-check (`git worktree list`) surfaces a task-named worktree with
   real uncommitted content and no open PR, the existing question is "is this abandoned or is a
   sibling session still writing to it" (liveness check) and "is it stale vs. the base branch"
   (staleness check). There is a THIRD, cheap, high-signal check worth running as soon as liveness
   is confirmed: grep the diff for a self-authored marker like `TEMP-VERIFICATIE-<taskId>: verwijderen
   vóór commit` / `TODO: remove before commit` / `DEBUG — delete before shipping`. Finding one is
   strong evidence the prior session had *already reached its own final cleanup pass* — i.e. the
   feature work itself was essentially done, and the session was interrupted specifically during
   the housekeeping step right before opening the PR, not somewhere in the middle of building the
   feature.
2. A second, correlated signal: an untracked runtime-state file (a JSON/config file the new code
   itself writes at runtime, analogous to an existing `InstellingenService`-style pattern already in
   the repo) containing exactly ONE entry that matches the task's own "How to test" instructions
   almost verbatim (e.g. task says "turn off the chat checkbox for a test document, ask a question
   only that document answers" → the runtime file has exactly one document with `gebruikChat: false`
   and nothing else touched). This is the fingerprint of a prior session actively walking through the
   task's own manual-test steps by hand, right up to the point of session interruption — not a
   half-built feature.
3. Both signals together mean: don't re-derive the implementation from scratch or assume partial
   work. Treat this as "verify it's actually complete, then do the final cleanup pass the marker
   itself asks for" — remove the marked debug code, reset/discard the manual-test runtime-state
   artifact (don't ship someone's mid-test toggle as if it were a real production setting), rebuild,
   and ship.

## Architecture / Mechanism

Concretely, on task 391: `git worktree list` found `coachingplatform-391-kennisbank-vlaggen`
(branch `task-391-kennisbank-vlaggen`) with 18 modified/untracked files and no open PR. Liveness
was confirmed dead (`git status --short` byte-identical across a multi-minute investigation window,
`git log HEAD..origin/main` = 0 commits behind). Grepping the diff surfaced:

```csharp
// TEMP-VERIFICATIE-391: verwijderen vóór commit — toont de ruwe gefilterde prompt zodat
// handmatig te controleren is dat een uitgevinkt bestand echt uit de prompt verdwijnt.
groep.MapGet("/debug-prompt/{doel}", (string doel, KennisbankService kennisbank) =>
    Results.Text(kennisbank.PromptDriehoek(doel)));
```

and the untracked `data/kennisbank/vlaggen.json` contained exactly one entry —
`{"bestandsnaam":"testdocument.md","gebruikChat":false,"gebruikTrainingen":true,"gebruikMotivationals":true}`
— matching the task's own "zet bij een testdocument het chat-vinkje uit" test step exactly. Both
were strong evidence the feature was fully wired at all 4 required call sites (confirmed true on
inspection) and the session had stopped mid-manual-verification, one step before its own planned
cleanup. Removed the debug endpoint, deleted the untracked test-state file (never committed —
convention in this repo is these runtime files are NOT tracked for the default/production tenant,
only for seeded demo tenants), rebuilt clean, and shipped.

## Implications for Jengo

- When step 0's ABANDONED-WIP-NO-PR VARIANT liveness check passes (diff is genuinely stable, not a
  concurrent session), spend one extra `grep -rn "TEMP\|TODO.*remove\|DEBUG.*before commit\|verwijderen vóór commit"`
  pass over the diff before deciding how much re-implementation work remains. A hit reclassifies the
  whole WIP from "unknown completeness" to "essentially done, needs only the cleanup its own author
  already flagged" — cheap, and it directly answers the question the rest of step 0 spends much more
  effort trying to infer indirectly (file:line reading, cross-referencing call sites).
- Never ship a self-marked debug endpoint, even if it is itself auth-gated the same as the rest of
  its route group — "marked for removal by its own author" is a stronger signal than "harmless if
  left in", and shipping it anyway needlessly widens the reviewed surface with dead code.
- Never commit a manual-test artifact left in an untracked runtime-state file as if it were an
  intentional production default — reset it (or, as here, simply don't `git add` it, matching the
  repo's own convention for that class of file) before finalizing.

## Connections to Existing Knowledge

- Extends the ABANDONED-WIP-NO-PR VARIANT step (4b) of the jengo-agi TODO-task prompt — this is a
  concrete completeness heuristic to apply once liveness is already confirmed, not a new gate.
- Sibling of [[headless-verify-internal-startup-migration-via-projectreference-console-harness]] —
  see the "Update" section added there this same session for the related instance-with-fake-DI
  extension used to verify this same task's filtering logic.

## Actionable Takeaways

- Add a marker grep to the abandoned-WIP liveness-check routine: once a worktree's diff is confirmed
  stable/dead, grep it for self-authored "remove before commit"-style comments before estimating how
  much work remains.
- Treat a matching untracked runtime-state file containing exactly the task's own manual-test
  scenario as corroborating evidence of the same thing, not a separate red flag.

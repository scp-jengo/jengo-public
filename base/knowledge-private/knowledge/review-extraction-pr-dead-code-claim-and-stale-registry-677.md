---
title: An extraction PR's "dead code, dropped entirely" claim is a fact to verify, and its repo's own component registry can go stale after a genuine extraction
source: JengoWork task 677 (jengo-agi board), review session, 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [review, extraction, dead-code, documentation-accuracy, jengo-components, component-registry]
relevance_to_jengo: applies to every "Extract X to jengo-components" sibling task in this same epic (14+ tasks), and to any future extraction-style PR in any repo with a similar catalog file
---

# Extraction PR dead-code claim + stale component registry

## Core Claim
Two distinct, cheap-to-catch findings recur specifically on "extract reusable code into a shared
component library" PRs, neither of which is a functional defect in the extracted code itself:
1. A README's stated reason for dropping a dependency ("grepped the whole source, never actually
   called anywhere, dead code") can be factually wrong even when the CONCLUSION (drop it) is
   correct — the dependency can be genuinely used, just exclusively within the part of the source
   the extraction correctly excludes.
2. The target repo's own component catalog/registry file (if one exists, e.g. `COMPONENTS.md`)
   can still list the newly-extracted component at its PRE-extraction source path, because the
   extraction PR itself never touches that file.

## Key Concepts
- **Used-but-excluded vs. dead**: a field/dependency declared in a class's constructor and never
  read within the KEPT subset of a large source file is not the same as "never called anywhere in
  the original" — check the WHOLE original file, not just the code the extraction is copying.
- **Already-extracted registry convention**: a repo's own component catalog often already has a
  precedent row for a PRIOR successful extraction (here, `ModelRouter`) showing the intended
  format once something is actually extracted (`Source: <new path> (this repo — extracted from
  <original path>, task <N>)`) — a stale sibling row is directly comparable and easy to spot.

## Key Relations
- Grepping only the code being COPIED into the new library will never reveal a false "dead code"
  claim — you have to grep the FULL original file, including the code being excluded, since the
  dependency may be used only there.
- A component-registry staleness finding and a documentation-accuracy finding are both real,
  in-scope, LOW-RISK findings on an otherwise-correct extraction — fix them directly in the same
  review session (same repo, trivial one-line/paragraph edits, zero functional risk) rather than
  bouncing the whole PR back to todo for paperwork.

## Architecture / Mechanism
On task 677 (jengo-components PR #50, extracting jengo-agi's `AgentCoordinator` core): the PR's
README claimed `PromptConfigurationService` was "declared in the constructor and never actually
called anywhere. Dead code in the original." Grepping the ORIGINAL `AgentCoordinator.cs` (not just
the extracted subset) found `_prompts.GetOverride(...)` called from `BuildDispatchPrompt` — itself
squarely inside the deliberately-excluded prompt-template layer. Dropping the dependency from the
extracted library is still correct (nothing in the reusable core reads it), but the stated
REASONING was wrong. Separately, `COMPONENTS.md`'s own `AgentCoordinator` row still pointed at
`jengo-agi/Services/AgentCoordinator.cs` as its "Source" — the exact pre-extraction convention the
table's own `ModelRouter` row shows was already established for FIXING once something moves.

## Implications for Jengo
- On any extraction-style PR, before trusting a "this dependency is dead code" claim, grep the
  WHOLE original source file for it, not just the portion being extracted.
- Check the target repo's own component/module registry file for a stale source-path row after
  merging an extraction — the repo's own established convention (a prior successful extraction's
  row) usually shows exactly what the corrected entry should look like.
- Both fixes are safe to make directly during review (pure documentation, zero functional change)
  rather than treated as CHANGES REQUESTED.

## Connections to Existing Knowledge
- Sibling to the general "claim to verify, not fact to inherit" family already documented at scale
  in `jengo-system-private/skills/clickup-refinement.md`'s review checklist (SIBLING-GATE-COUPLING-
  STALE-ON-DELETION, CAPABILITY-REMOVAL SAFETY-CLAIM NOT RE-TRACED POST-MERGE CHECK) — this is the
  extraction-specific variant of the same instinct.
- See also [[sibling-extraction-prs-shared-changelog-conflict-677-722]]: merging this PR is exactly
  what made the very next sibling PR (task 722) go CONFLICTING on the shared changelog file, and
  that follow-up review re-found and fixed this same PromptConfigurationService sentence in
  `AGENT_PROGRESS.md`, which this doc's own fix (README.md/COMPONENTS.md only) had missed.

## Actionable Takeaways
- Add a "grep the WHOLE original file, not just the copied subset" step whenever reviewing any of
  this repo's 14+ sibling "Extract X to jengo-components" tasks.
- Check `COMPONENTS.md` for a stale row on every such review, using the `ModelRouter` row as the
  reference format for what a correctly-updated entry looks like.

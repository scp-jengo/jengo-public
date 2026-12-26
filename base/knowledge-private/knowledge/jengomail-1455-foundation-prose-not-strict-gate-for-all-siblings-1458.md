---
title: JengoMail task 1455 "foundation for X/Y/Z" prose is not a strict gate for every named downstream task
source: JengoWork task 1458 (Split Inbox), TODO dispatch, 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [jengomail, dependency-check, prose-declared-predecessor, worktree]
relevance_to_jengo: prevents wrongly treating an epic-level "this is the foundation for A/B/C" description as a uniform hard gate across all named downstream tasks
---

# JengoMail 1455 foundation prose is aspirational roadmap framing, not a uniform technical gate

## Core Claims
1. Task 1455 ("Fundament: achtergrond-sync + lokale cache") names itself in its own
   description as the foundation for tasks 1456, 1458, 1462, 1467, 1468.
2. As of 2026-09-09, 1455 is still `todo` with zero real implementation — the repo has
   no `CachedMessages` table, no `SyncService`, no `Streams` table anywhere on `develop`
   (confirmed via repo-wide grep). Its own worktree (`jengomail-1455`,
   `feature/1455-mail-sync-cache`) holds only an uncommitted `AGENT_PROGRESS.md` plan
   stub with zero diff against `develop` — a prior session planned but never wrote code.
3. Despite that, three of the five downstream tasks it names as depending on it have
   ALREADY shipped and merged to `develop`: 1462 (semantic mail index, PR #4), 1466
   (agenda instant event, PR #5), 1467 (contact panel, PR #6).
4. Task 1458 (Split Inbox) is different: its own AANPAK explicitly says
   "AFHANKELIJK VAN 1455" and its concrete technical plan (`streamId` column on
   `CachedMessages`, classification "bij sync" in batches) literally cannot exist
   without 1455's schema/pipeline. This is a genuine, not aspirational, dependency.

## Key Relations
- 1455's description-level "this is the foundation for A, B, C, D, E" is roadmap/vision
  framing at the epic level, not a strict per-task technical gate.
- Whether a specific downstream task is ACTUALLY blocked depends on whether that task's
  own concrete Done-when/AANPAK requires the artifacts 1455 would produce (tables,
  services) — not on whether the epic-level prose lists it as a beneficiary.
- 1462/1466/1467 evidently found their own path to shipping (e.g. live-IMAP reads, or a
  narrower cache of their own) without needing 1455's shared cache layer.

## Implications for Jengo
When the PROSE-DECLARED PREDECESSOR check in the TODO dispatch prompt fires because a
task names an upstream by prose (not the formal `dependencies` array), don't stop at
"upstream task X is not terminal-status, therefore blocked." Also check: does THIS
task's own concrete plan/Done-when literally require artifacts only X produces? If a
sibling task under the same "foundation for..." umbrella already shipped without X,
that's a signal the gate is per-task, not uniform — verify by grepping the codebase for
the specific tables/services this task's own AANPAK names, the same way this session did
for `CachedMessages`/`SyncService`/`Streams`.

## Connections to Existing Knowledge
Reinforces the TODO-dispatch prompt's own PROSE-DECLARED PREDECESSOR + UPSTREAM-DEPENDENCY
SHORT-CIRCUIT sections — this is a real, confirmed instance of that check firing
correctly, plus the refinement that sibling-task outcomes are informative about whether
a shared "foundation" epic is a hard gate in practice for THIS task specifically.

## Actionable Takeaways
- A future dispatch to task 1455 itself should reuse the existing `jengomail-1455`
  worktree/branch (real plan already exists, uncommitted) rather than starting fresh.
- A future dispatch to 1456 or 1468 (the two remaining tasks named alongside 1458 as
  depending on 1455) should run the same grep-for-required-artifacts check before
  assuming they're blocked or free — don't assume either way from the epic prose alone.

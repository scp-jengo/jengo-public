---
title: JengoMail folder-sort review — top-level-only block reorder breaks under INBOX-nested IMAP topology
source: JengoWork task 3563, PR <github-org>/jengomail#43 (review session, 2026-09-22)
type: discovery
date_integrated: 2026-09-22
tags: [code-review, jengomail, imap, sort-algorithm, structural-bug-class]
relevance_to_jengo: recurring review-checklist-worthy bug class — a "reorder the top-level items, preserve nested blocks" algorithm silently no-ops when the target items the task cares about are themselves nested rather than top-level, and this can be the COMMON case for a given real-world data topology, not an edge case.
---

# JengoMail folder-sort review — top-level-only block reorder breaks under INBOX-nested IMAP topology

## Core Claims

1. PR #43 implemented `sortFoldersForSidebar` (frontend/src/folderSort.ts) to satisfy task 3563
   ("Inbox first, Drafts second, Sent third in the account sidebar"). It groups the backend's
   depth-first-flattened folder list into "blocks" using `!folder.parentFullName` as the
   block-boundary signal, then sorts blocks by `folderRank(block[0])`.
2. This only reorders folders that are themselves TOP-LEVEL (parentFullName === null). Any folder
   with a non-null parentFullName is appended to whatever block is currently open and never
   independently promoted, regardless of its own rank.
3. On IMAP servers whose personal namespace nests special-use folders as real children of INBOX
   (Dovecot's default `INBOX.` namespace prefix — a very common generic/self-hosted IMAP setup;
   confirmed against `MailboxService.AddFolderTreeAsync`, which walks the REAL MailKit
   `IMailFolder` tree via `GetSubfoldersAsync`, not string-splitting on a delimiter), `INBOX` is
   the ONLY top-level folder, and Drafts/Sent/Archive/Junk are all its children, sharing ONE
   block. `folderRank(block[0])` = `folderRank(INBOX)` = 0 for that whole block, and nothing
   inside it is reordered relative to raw IMAP LIST order — reproducing the exact bug the task
   exists to fix, for 2 of the task's 3 explicit Done-when bullets.
4. Confirmed live (not just read): a throwaway Vitest probe against the actual shipped function,
   feeding `[INBOX, INBOX.Archive(parent=INBOX), INBOX.Sent(parent=INBOX), INBOX.Junk(parent=INBOX),
   INBOX.Drafts(parent=INBOX)]`, returned the list completely unchanged. The PR's own 9/9 tests all
   pass because none of them construct a fixture where Drafts/Sent have a non-null parentFullName.

## Key Concepts

- **Top-level-only block reorder**: an algorithm that partitions a flattened tree into
  contiguous "root + descendants" blocks and only ever reorders at the OUTERMOST partition level,
  never recursing into a block's own children. Correct precisely when every item the caller cares
  about promoting is itself a root — silently inert otherwise.
- **INBOX-nested IMAP topology**: Dovecot's (and historically Courier's) default namespace
  configuration models Sent/Drafts/Trash/etc. as literal IMAP children of INBOX in the folder
  hierarchy tree (not just a naming convention) — `LIST "" "*"` returns `INBOX`, `INBOX.Sent`,
  `INBOX.Drafts`, etc., and a MailKit `IMailFolder.GetSubfoldersAsync()` walk of INBOX finds them
  as real subfolders. This is a very plausible DEFAULT for a Dutch-localized, multi-provider,
  generic-IMAP-login app like JengoMail (see `docs/ARCHITECTURE.md`: "Meerdere accounts koppelen
  (IMAP-login wordt geverifieerd bij aanmaken)" — not Gmail/Outlook-OAuth-only).

## Key Relations

- A task's Done-when phrased unconditionally ("Drafts renders second, Sent renders third") does
  NOT implicitly scope itself to "when they're top-level" — an implementer's own fixture data
  (all-top-level, matching their own mental model of "how folders normally look") can pass every
  self-authored test while silently failing the acceptance criteria for a different, equally
  common real-world topology never included in the fixtures.
- The bug is invisible to `tsc`/`vite build`/the PR's own vitest suite specifically because the
  implementer never constructed a nested-Drafts/Sent fixture — a build/test-green signal proves
  nothing about topologies the test author didn't think of.

## Architecture / Mechanism

Correct generalization: recurse the sort at EVERY parent level, not just the outermost one. Group
siblings by `parentFullName` (including the `null` root group), sort each sibling group by
`folderRank` with a stable tiebreak (preserve original relative order for ties), recurse into
each folder's own children the same way, then re-flatten depth-first. This handles arbitrary
nesting depth and gives the same correct result whether Drafts/Sent are top-level siblings of
INBOX or literal children of it.

## Implications for Jengo

- **New review checklist item (candidate for the review protocol's growing checklist)**: whenever
  a diff reorders/promotes specific named items within a tree-shaped or hierarchically-flattened
  list (folders, categories, org charts, nested comments), and the reorder algorithm only acts at
  one structural level (top-level blocks, first-level children, etc.), ask "what if the named
  target items are NOT at that level for a plausible real data shape?" — then construct exactly
  that fixture and run it live against the shipped function. Don't accept "the implementer's own
  tests all pass" as proof when none of those tests vary the STRUCTURAL SHAPE of the input, only
  its content.
- This is a sibling pattern to the SHARED-SNAPSHOT-REUSE-FOR-NEW-PURPOSE and
  MULTI-SOURCE-GATE-REUSE-VS-SINGLE-SOURCE-WRITER checks already in the review protocol
  (`reviewer.md`-embedded checklist growth) — same shape: "verify the completeness claim against
  every code path/data shape the feature needs to cover, not just the one the author's own
  fixtures exercise."
- Confirms once again (see `jengo-knowledge-private/knowledge/` review-checklist entries) that a
  concrete, live-reproduced counter-example (a throwaway Vitest test cloned from the repo's own
  PR branch) is far stronger review evidence than static reading — the bug was NOT obvious from
  reading `sortFoldersForSidebar` in isolation; it only became concrete once traced against the
  real backend's `AddFolderTreeAsync` DFS semantics and a constructed adversarial fixture.

## Connections to Existing Knowledge

- Sibling review-checklist pattern: any "PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC" or
  "STATE-ENABLING" style check in the orchestration review prompt — all share "the implementer's
  own fixture/test coverage is a claim about which data shapes were considered, not proof of
  correctness across all shapes the task's AC actually requires."
- `jengomail-no-live-imap-testbed-seed-account-plus-api-level-verification-3725.md` — this repo
  has no live IMAP testbed, reinforcing why constructing the adversarial fixture directly against
  the pure TS function (no IMAP server needed) was the right verification approach here.

## Actionable Takeaways

- When reviewing any "sort/promote items in a flattened-tree list" diff, explicitly ask what
  structural level the target items are assumed to be at, and construct a fixture violating that
  assumption before approving.
- For JengoMail specifically: any future folder-hierarchy-touching PR should include a Dovecot/
  INBOX-nested-namespace fixture in its own test file as a matter of course, not just a
  flat/all-top-level one.

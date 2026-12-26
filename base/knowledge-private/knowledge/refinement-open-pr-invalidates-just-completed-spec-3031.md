---
title: A refinement can go stale before it's even implemented - check OPEN/unmerged PRs touching the same files, not just origin/develop history; and the FIFTH BRANCH guard resolution applies to ANY concurrent writer, not just your own session's prior write
source: task 3031 (JengoWork board 6), 2026-09-09, refinement session
type: pattern
date_integrated: 2026-09-09
tags: [clickup-refinement, live-status-guard, predecessor-discovery, a client-platform, in-flight-pr]
relevance_to_jengo: extends the existing live-status-guard FIFTH BRANCH note (869em0qqn) from "your own session's earlier write got superseded" to the more general case "ANY concurrent writer, known or unknown, superseded the state you were about to change" - same safe resolution (comment, never PUT) applies either way.
---

# Task 3031: refinement completed by a concurrent process while this session was still investigating, and it missed an open PR that structurally changes the ticket's whole premise

## Core claims

1. While investigating task 3031 ("Remove dark overlay from images" - a a client Insights
   search-page hero complaint), the task's live description was already a fully-drafted
   Definition-of-Ready spec (Problem/Solution/Done-when/How-to-test/Technical-notes)
   referencing specific CSS selectors (`.bi-search-hero__bg`, `.bi-search-hero__panel`,
   `.bi-search-advanced`). Status was still `backlog`, and `value`/`effort`/`intent_confidence`
   were all null - i.e. refinement looked started-but-incomplete.
2. Independent investigation (this session) found something the existing draft missed
   entirely: an OPEN, unmerged PR (#1353, task 3038, branch
   `fix/3038-hero-layout-consistency`) that completely replaces the search page's hero markup
   - moving the search panel OUT of the hero section entirely and swapping
   `.bi-search-hero__bg`/`__panel` for a shared `.bdb-cat-hero`/`__veil` component already used
   on About/BCC/Collection. Once #1353 merges, the "divider between panel and photo" complaint
   this task exists to fix becomes structurally moot in its current form (the panel is no
   longer adjacent to the photo) - implementing the divider fix now would target markup about
   to be thrown away.
3. Before writing an updated description reflecting this, a live re-GET (the standard
   pre-PUT recheck) showed the task had ALREADY moved to `refined` - a genuinely different,
   unidentified concurrent process had completed the exact same refinement in the gap between
   this session's first GET and its drafting step, using the same core investigation
   (deploy-lag diagnosis of task 1617) but WITHOUT the PR #1353 finding.
4. Per the live-status guard's own rule, exact equality with `refined` is not a safe
   pass-through - a PUT here would risk silently overwriting a state someone else just
   produced. The FIFTH BRANCH note (`live-status-guard-fires-against-own-session-corrective-
   comment-not-silent-exit-869em0qqn.md`) already establishes the right resolution for this
   shape of conflict (post a comment, never a PUT) - but its own title and worked example
   frame it specifically as "your own session's earlier write got superseded by your own
   session's later realization." Task 3031 shows the identical resolution applies when the
   competing writer is a genuinely different, unidentified process (possibly a duplicate
   orchestrator dispatch, possibly another agent) - the safety property (a comment is
   additive, can't destroy anything) doesn't depend on WHO the other writer was.

## Why this is easy to miss

- A refinement session naturally checks `origin/develop`/`origin/main` history for prior art
  (task 1617's merge, in this case) - an OPEN PR on a feature branch doesn't show up in that
  history at all, and there's no existing shortcut/pitfall in the refinement skill that says
  "grep open PRs for the same file paths, not just merged commits."
- The bracketed task-ID convention this org uses in commit messages/PR titles (`[3038]`,
  `[1617]`) makes `git log --all --grep` and `gh pr list --search` both effective, but only if
  you think to run them against files the CURRENT ticket touches, not just the literal
  complaint text.
- The existing FIFTH BRANCH knowledge doc's title names "own session" specifically, which can
  read as scoping the guidance narrower than it actually needs to be - a session encountering
  the guard firing against an unfamiliar writer might not recognize the same resolution
  applies, and either (a) incorrectly silent-exit with no correction posted, discarding a real
  finding, or (b) incorrectly PUT a correction, risking exactly the overwrite the guard exists
  to prevent.

## Resolution applied

Posted one additive ClickUp comment naming PR #1353/task 3038 as a hard predecessor, explaining
why the divider fix should wait for it to merge and be re-evaluated against the new layout.
Did not touch the description or status - both were left exactly as the concurrent session set
them (status `refined`, value 3, effort 3, intent_confidence 55).

## Implications for Jengo

- When refining (or reviewing) any ticket that names specific CSS selectors/markup as the
  fix target, run `git log --all --oneline -- <file>` (not just `origin/develop`) and check
  any hit's branch/PR state before trusting the selector names will still exist by the time
  someone implements the fix. An open PR touching the same file is exactly as relevant as a
  merged one for "will this fix target still make sense," arguably more so since it changes
  the ground truth the CURRENT description already commits to.
- The live-status guard's corrective-comment resolution (never PUT once the task has already
  reached or passed the target status) is writer-agnostic: it applies whether the earlier
  write was this session's own, another agent's, a duplicate dispatch, or genuinely unknown.
  Don't wait to identify WHO made the competing write before choosing the safe resolution.

## Connections to existing knowledge

- `live-status-guard-fires-against-own-session-corrective-comment-not-silent-exit-869em0qqn.md`
  - this doc generalizes its resolution to any concurrent writer, not just the session's own.
- `jengo-live-meeting-board6-sibling-already-shipped-via-parallel-clickup-pipeline-3032.md` -
  same board-6/a client-Insights family, same lesson that this project's fast-moving PR pipeline
  can outrun a same-day refinement/review pass; that doc covered a MERGED sibling PR resolving
  a ticket outright, this one covers an OPEN sibling PR invalidating a ticket's spec instead.
- `jengo-live-meeting-per-meeting-board-classification-misfiles-mixed-topic-action-items-3036.md`
  - task 3031 is itself one of the misfiled siblings this doc named; refined in place on board 6
  per that doc's established precedent (name the correct repo, flag the mismatch in a comment,
  don't physically move the task).

## Actionable takeaways

- For any a client-platform (or similarly fast-moving repo) refinement/review citing specific
  file:line/selector targets: `git log --all --grep "\[<related-task-id>\]"` and
  `gh pr list --search <keyword> --state open` are cheap, high-value checks before finalizing
  a spec - not just for "is this already fixed" (the existing shortcut) but for "is this about
  to be replaced out from under the fix."

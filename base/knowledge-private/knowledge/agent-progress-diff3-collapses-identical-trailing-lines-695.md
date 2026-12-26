---
title: git diff3 silently collapses two IDENTICAL trailing lines from both sides of an AGENT_PROGRESS.md conflict — a "clean" resolution can still misattribute a shared line
source: task 695, PR #36 (jengo-components, ImageDropzone + PhotoCropModal extraction, review session)
type: discovery
date_integrated: 2026-09-06
tags: [git, merge-conflict, diff3, agent-progress, jengo-components, code-review]
relevance_to_jengo: jengo-components' extraction cluster (14+ sibling tasks, one shared AGENT_PROGRESS.md) hits this append-conflict shape on nearly every PR; this is a specific, previously-undocumented sub-case of it that a naive "just delete the markers" resolution gets wrong silently.
---

# git diff3 collapses identical trailing lines shared by both sides of a conflict

## Core Claims

1. `jengo-components-agent-progress-conflict-trivial-684.md` already documents that AGENT_PROGRESS.md
   append conflicts in this repo are trivial to resolve (keep both sibling entries, any order). This
   doc covers a narrower, previously-unseen wrinkle: when BOTH sibling entries end with the exact
   same literal line (e.g. `Left: nothing for this task.` — the common case whenever an extraction
   task genuinely leaves nothing outstanding), git's diff3 conflict-style merge aligns and collapses
   that shared trailing line to a SINGLE copy sitting OUTSIDE both `<<<<<<<`/`>>>>>>>` conflict
   blocks, rather than showing it twice (once per side).
2. Reviewed side-by-side: this task's own branch tip (commit `cd9b9b1`) has its 695 entry ending in
   its own `Left: nothing for this task.` line; the sibling's commit on `origin/main` has the 697
   entry ending in the identical literal line. After `git merge origin/main --no-edit`, the resulting
   conflict block contained ONLY the 695 prose (ending at "no errors.") inside `<<<<<<< HEAD`, then
   the 697 prose (ending at "provider).") inside the `=======`/`>>>>>>> origin/main` half, followed
   by a SINGLE un-conflicted `Left: nothing for this task.` line.
3. This is not data loss in the git-object sense (nothing was deleted from either commit's history),
   but a naive resolution — delete the conflict markers, keep the file as-is — visually reads as "the
   697 entry's own Left line" and leaves the 695 entry with NO trailing Left line of its own,
   silently reattributing shared content and breaking the established one-line-per-entry format this
   file otherwise follows strictly.

## Key Concepts

- **diff3 alignment is line-content-based, not entry-based.** Git's merge algorithm doesn't know
  these lines belong to two semantically distinct log entries — it just sees the longest common
  suffix between the two conflicting hunks and pulls it out of the markers. A recurring boilerplate
  phrase (this repo's own convention: every entry ends with `Left: ...`) is exactly the shape that
  triggers this.
- **The generic "APPEND MEANS APPEND" guard in the review checklist already half-covers this** (its
  "narrower variant" note: an old_string anchored on the prior entry's last prose sentence but
  stopping short of that entry's own trailing "Left:" line inserts a new heading between the prose
  and the Left line). This doc documents the same visual symptom arising from a DIFFERENT root cause
  — not an Edit-tool anchoring mistake, but git's own diff3 merge algorithm — so the fix pattern
  ("read the post-edit file around the seam and confirm both entries' own trio is contiguous") is
  identical, but the trigger (a plain `git merge`, no Edit tool involved) is new.
- **`git diff -- AGENT_PROGRESS.md` after resolution shows a nonzero deletion count purely from this
  collapsing**, even in a fully-correct resolution — one previously-single `Left:` line becomes two
  after the fix, which itself line-diffs as "1 line removed, 2 lines added" relative to the raw
  post-merge (pre-fix) file. The usual "confirm the diff is a pure addition" sanity check (written
  for the destructive full-file-replace case) doesn't directly apply here; the right check is instead
  reading the resolved file around the seam and confirming each entry's own Done/Verified/Left trio
  is intact and un-reordered.

## Implications for Jengo

- On ANY AGENT_PROGRESS.md merge conflict (in jengo-components or any other repo following this same
  append-log convention), after resolving with "keep both entries," explicitly check whether the
  trailing line of each entry is present and attributed correctly — don't trust that an absence of
  `<<<<<<<`/`=======`/`>>>>>>>` markers means the merge captured everything each side actually wrote.
  Diff each side's OWN pre-merge commit (`git show <branch-tip>:<path>` / `git show
  origin/<base>:<path>`) against the merged result for the specific trailing line if in doubt.
- The fix is mechanical and cheap: re-insert the missing copy of the shared line right after the
  entry that's missing it (both copies are then present, one per entry, matching the file's own
  established convention).

## Connections to Existing Knowledge

- Direct refinement of `[[jengo-components-agent-progress-conflict-trivial-684]]` (this repo's
  merge conflicts here are trivial, but "trivial" still needs one extra check when both sides share
  a literal trailing line).
- Same failure family as the "APPEND MEANS APPEND" / "narrower variant" guidance already baked into
  the reviewer's own dispatch prompt (Edit-tool anchoring can also misplace a trailing Left line) —
  this doc is the git-merge-triggered sibling of that Edit-tool-triggered case.

## Actionable Takeaways

- When resolving an AGENT_PROGRESS.md (or similar append-log) merge conflict where both sides'
  entries end in the same boilerplate phrase, always re-read the resolved seam and confirm BOTH
  entries retain their own trailing line — don't assume "no markers left" is sufficient.
- If the shared line is missing after a mechanical "keep both" resolution, duplicate it once for the
  entry that's missing it; this is a 1-line fix, not a full re-resolution.

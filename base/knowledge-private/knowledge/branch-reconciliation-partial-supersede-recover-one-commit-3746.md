---
title: Branch reconciliation - partial supersede with one commit genuinely still needed
source: JengoWork task 3746 (Coach OS / coachingplatform)
type: pattern
date_integrated: 2026-09-19
tags: [branch-reconciliation, git, clickup-refinement, coachingplatform]
relevance_to_jengo: extends the existing branch-reconciliation shortcut in clickup-refinement.md, which only covers the two extremes (all flagged branches safe-to-delete, or none) — this is the common middle case
---

## The gap

`clickup-refinement.md`'s BRANCH-RECONCILIATION VERIFIED-SAFE CLEANUP CHECK shortcut assumes a
flagged branch is either (a) already merged elsewhere — safe to delete outright, or (b) not
verifiable — falls back to full refinement. It has no path for the actual common case: a big
closed-unmerged PR whose feature scope was later re-implemented and merged as several smaller,
separately-reviewed PRs, EXCEPT for one small trailing commit that never got the same treatment
and is still a real, live gap.

## What the scanner's "N ahead / M behind" figure can hide

The reconciliation task's own stats compared the branch to a **snapshot** of develop (the commit
where the source PR was closed), not live develop HEAD. `git log origin/develop..origin/<branch>`
against the CURRENT develop told a completely different story: 50+ commits unique to the branch,
because the whole original feature (a multi-tenant platform rewrite) was still formally unmerged.
Trusting the task's "1 ahead / 1 behind" figure at face value would have missed that the bulk of
the branch was actually already-superseded history, not a small diff.

**Always run `git log origin/<base>..origin/<branch>` yourself** before accepting a scanner's
ahead/behind count in a reconciliation task description — it can be stale relative to a point in
time, not live HEAD.

## How to tell superseded from still-needed

Grep develop's own commit log and file contents for the same functional area (`git log
origin/develop --oneline -i --grep=<keyword>`, and `git show origin/develop:<path>` on files the
branch touches). If develop's current file content already reflects the intended end state
(feature present, bug fixed) via commits with DIFFERENT SHAs/messages, that portion of the branch
is superseded — safe to abandon without merging.

The one commit added AFTER the branch's originating PR was closed is a separate question: check
it against develop's CURRENT file content specifically, not the old PR's diff. In this case
`git show origin/develop:tools/_check_logs.py` still had the exact broken import pattern the
trailing commit fixed — proving that one commit was never superseded and would still fix a real
bug if landed.

## Execution: cherry-pick just the survivor, expect a conflict

`git checkout -b <name> origin/<base>` then `git cherry-pick <sha>` — if develop's file
independently evolved since the original commit was authored (e.g. a credential ID was bumped in
a later, unrelated commit), the cherry-pick conflicts exactly at that line. Resolve by keeping
develop's newer state (credential ID, established naming pattern) while applying the older
commit's structural change (import migration) — check for a sibling commit already on develop
doing the same kind of migration to a different file, and match its exact pattern/style rather
than inventing your own resolution.

## Resulting task classification

This is NOT the "verified-safe cleanup" shortcut's `testing` resting state, because it produces
a genuinely new, code-changing, unreviewed PR — not just branch deletion. Land it at `review`
instead (with `implementation_confidence` set alongside `intent_confidence`, since the same
session did both the verification AND the implementation), so a normal review pass covers the
recovered commit before it merges.

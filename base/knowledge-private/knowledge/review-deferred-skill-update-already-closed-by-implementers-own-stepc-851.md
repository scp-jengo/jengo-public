---
id: review-deferred-skill-update-already-closed-by-implementers-own-stepc-851
tags: [review, deferral-target-check, jengo-system-private, taskmanager]
domain: review
---
# A PR's Own Deferred-Skill-Update Note Can Already Be Closed By The Implementer's Own Mandatory Step C — Check Before Re-flagging Or Re-implementing

**Learned:** 2026-09-01, JengoWork task 851 (taskmanager, PR #30, "Story Points field +
refinement-exit gate")

## Context

Every orchestration session ends with a mandatory "Step C: SYSTEM UPDATE" that lets the agent
directly edit `jengo-system-private/skills/*.md` when it found a better way to work — no
separate ClickUp/JengoWork task needed, since these are shared repos the agent can push to
in the same session.

Task 851 asked for two things: (1) a Story Points field on tasks, and (2) that the refinement
flow also fills Story Points in. PR #30's own body and its `AGENT_PROGRESS.md` entry explicitly
flagged (2) as unfinished: *"jengo-system-private/skills/clickup-refinement.md's Phase 4 ...
should also send story_points — tracked separately since that's a different repo, not part of
this PR."*

This is exactly the shape the review protocol's **DEFERRAL-TARGET CHECK** warns about: a
deferral claim naming a downstream target, to be verified rather than trusted. The check as
written assumes the target is another ClickUp/JengoWork task and has you fetch and read its
scope. Here the "downstream target" was instead the SAME implementing session's own Step C
system-update obligation on a different, unlisted repo.

## What actually happened

Grepping `clickup-refinement.md` for `story_points` during review turned up a `2026-09-01,
task 851, PR <github-org>/taskmanager#30`-dated paragraph already added to Phase 4, instructing
future refinement passes to estimate and send `story_points` in the same PUT as Value/Effort.
`git log --oneline -- skills/clickup-refinement.md` confirmed a real commit
(`ed545bb skill: clickup-refinement — estimate Story Points during refinement...[851]`), already
pushed and matching `origin`. The implementing session had done this itself, in the same
session that opened PR #30, as its own mandatory Step C — it just never went back and updated
the PR body / AGENT_PROGRESS note to say so, leaving the "tracked separately, not part of this
PR" language stale and misleading on its face.

Had this review trusted the PR's own "left" note literally, it would have either (a) held the
task open pending a task that was never going to be created (nothing tracks jengo-system-private
skill edits as JengoWork tasks), or (b) burned a review cycle writing the skill update itself
under the assumption it was still missing.

## The generalized check

When a PR/task defers part of its own acceptance criteria to "the {X} skill should also do Y",
and X is a `jengo-system-private`/`jengo-identity-private`/other shared-repo skill or protocol
file (not a trackable ClickUp/JengoWork task), don't stop at reading the deferral note. Before
treating it as an open gap:

1. Identify the exact file the deferral names.
2. `git log --oneline -N -- <path>` in that shared repo (already on disk, no clone needed) and
   look for a commit dated the same day, same task ID, or referencing the same PR number.
3. If found and pushed (`git status` clean, HEAD matches `origin`), the gap is already closed —
   treat the PR's own "left"/"tracked separately" language as stale prose, not current state,
   and say so plainly in the review comment rather than re-flagging or duplicating the work.

This is the shared-repo-specific cousin of the existing DEFERRAL-TARGET CHECK: instead of
fetching a sibling task's description, you `git log` a sibling file the reviewing agent already
has full read/write access to.

## Reuse

Any review of a task whose acceptance criteria spans "a code repo PR" + "a shared
skill/protocol update" — check the shared repo's own git log for a same-day, same-task-ID
commit before assuming the second half is still outstanding. This is likely to recur on any
task shaped like "do X, and make the {refinement/todo/review} skill do X automatically going
forward," since that phrasing routes the second half through Step C by construction.

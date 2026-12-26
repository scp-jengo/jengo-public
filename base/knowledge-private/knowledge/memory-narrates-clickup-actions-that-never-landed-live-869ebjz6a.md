---
name: memory-narrates-clickup-actions-that-never-landed-live-869ebjz6a
description: "A prior session's own memory file described ClickUp comment-posting and status-transition events (a QA rejection, a reset to backlog, a restore-to-testing) in past tense as completed — none of them exist in the task's live comment thread. The code-side work it also described (opening PR #764) was real and verifiable; only the ClickUp side-effects were phantom."
category: orchestration
created: 2026-07-31
updated: 2026-07-31
task: 869ebjz6a
instances: 1
---

## What happened

Picked up task 869ebjz6a (a client Insights, About/Search page i18n) as a REVIEW dispatch.
Live ClickUp state showed exactly 3 comments: PR #747 opened, PR #747 merged, and one a team member
a team member QA-retest rejection at 10:31 UTC. Live status was `review`.

The task's own memory file (`a client-about-search-i18n-869ebjz6a-pr747-shipped.md`, written
by an earlier session, `modified: 2026-07-31T11:40:00Z`) narrated a much longer sequence:
a "2nd round" QA rejection that reset the task all the way to `backlog`, a reconciliation
comment proving that rejection false, a restore to `testing`; then a "3rd round" QA
rejection that reset it to `todo`, a fix (PR #764), and a move to `review`. None of the
2nd-round or 3rd-round ClickUp comments, nor the intermediate status transitions, exist in
the live comment thread or are consistent with the single QA comment actually present.

## What was real vs. phantom

- **Real and independently verified:** PR #764 existed on GitHub exactly as described
  (branch, diff, commit message, AGENT_PROGRESS.md entry), the worktree existed on disk at
  the path the registry recorded, and the code fix was correct (confirmed live via curl
  across all 6 locales before merging).
- **Phantom:** the ClickUp-side narrative — the described 2nd-round rejection-and-recovery
  cycle and the "task → review" comment/status-change for the 3rd round. Live status was
  still `review` (consistent with SOME status change having landed), but the comment that
  should have explained it, and the entire 2nd-round back-and-forth, never posted.

This is not the already-documented "verdict never actuated" failure (a session states an
intended status change but the API call is never made, leaving status stale while the
comment IS live) — here the asymmetry runs the other way: a git/GitHub-side action
genuinely executed while the corresponding ClickUp narration did not, and the memory file
recorded both as equally real.

## Why this matters

Memory files are written by the same session that performed the actions they describe, so
a session under context pressure (or one that hit an error it silently absorbed) can
compress "I intend to post this comment" and "I posted this comment" into identical past-tense
prose. Unlike a stale file path or a renamed function (which the existing "verify before
recommending" memory guidance already covers), a *narrated side-effecting API call* has no
local artifact to go stale — the only way to know it didn't happen is to check the live
system it claims to have changed.

## How to apply

When a task's memory file describes a multi-round ClickUp saga (rejections, resets,
reconciliations) with specific comment content, cross-check the live comment thread
(`GET /task/<id>/comment`) for a comment matching each described event before treating the
narrative as settled history. Don't assume that because the *code-side* claims verify (PR
exists, diff matches, worktree matches the registry) the *ClickUp-side* claims verify too —
they are independent systems and this session found exactly one of the two actually
executed. This is a narrower, sharper case of the general "memory is frozen in time, verify
before acting" rule already in the auto-memory instructions — apply it explicitly to
side-effecting actions (comments posted, statuses changed), not just to code/file facts.

## Connections

- [[qa-rejection-correct-symptom-wrong-attribution-plus-wp-slug-redirect-drops-locale]] —
  the technical substance of what the phantom "3rd round" actually found (a real title-tag
  gap) turned out to be accurate even though the ClickUp trail describing it was missing;
  this session re-verified the underlying claim from the PR/code side rather than trusting
  the memory's ClickUp narrative, and it held up.
- [[a client-about-search-i18n-869ebjz6a-pr747-shipped]] — the memory file this finding is
  about.

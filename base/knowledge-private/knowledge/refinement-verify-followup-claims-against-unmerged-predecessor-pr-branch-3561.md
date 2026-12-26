---
title: Refinement — verify a follow-up ticket's stated numbers against an unmerged predecessor PR branch, not develop
source: task 3561 (a client Insights, "Dead CSS cleanup follow-up")
type: pattern
date_integrated: 2026-09-17
tags: [clickup-refinement, hard-predecessor, git-worktree, a client-insights, verification]
relevance_to_jengo: recurring refinement-phase pattern — any backlog ticket that is an explicit follow-up to a still-open predecessor PR and cites concrete measurements/counts
---

# Refinement — verify a follow-up ticket's numbers against the predecessor's PR branch, not develop

## Core Claim
When a BACKLOG ticket is an explicit follow-up to a named predecessor task and cites concrete
numbers (class counts, percentages, a script's output) that depend on tooling/files the
predecessor was supposed to ship, checking those numbers against `develop` first is the wrong
default if the predecessor's PR is still open — `develop` won't have the tooling yet and the
check will falsely look unverifiable. Fetch the predecessor's own PR branch into a detached
worktree and run the cited tool there instead.

## What happened
Task 3561 ("Dead CSS cleanup follow-up") cited a table of per-file dead-CSS percentages
"re-measured 2026-09-17" and named `scripts/css/find_dead_css_classes.py` and a
`wordpress/theme/assets/css/main/` partial split as already shipped by task 3129. Neither
existed on `origin/develop` — task 3129's own PR (#1502) was still `OPEN`, created the same
day. `git worktree add /c/temp/verify-3561 fix/3129-dead-css-cleanup --detach` + running the
script there reproduced the ticket's numbers exactly (main.css 1136/754/66.4%, etc.),
confirming the ticket's factual claims were accurate against the state #1502 will produce once
merged — just not yet checkable against the trunk.

## Resolution
This is a HARD PREDECESSOR case (per the refinement skill's existing "predecessor chain alone
is not an open decision" guidance), not a needs-input case and not a reason to skip
verification. Named PR #1502 explicitly as the first Done-when checkbox and a "HARD
PREDECESSOR" line, then refined normally — moved to `refined`, did not bounce.

## Reuse
Before concluding a follow-up ticket's cited measurements are "unverifiable until the
predecessor ships": check `gh pr list --search "<predecessor-task-id>"` for an open PR, `git
worktree add <scratch-dir> <predecessor-branch> --detach`, and re-run the ticket's own cited
tool there. A clean worktree removal (`git worktree remove <path> --force`) afterward keeps
the base repo clean. This turns a "trust the ticket's numbers" leap of faith into a verified
fact in ~2 minutes, and is the same technique as the nested-worktree A/B build-verify pattern
(`a client project-stale-origin-remote-plus-nested-worktree-ab-build-verify-1680.md`) applied to
refinement-phase fact-checking instead of implementation-phase build verification.

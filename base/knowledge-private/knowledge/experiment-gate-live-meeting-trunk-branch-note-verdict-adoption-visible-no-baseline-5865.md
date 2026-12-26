---
title: Judging a repo-mapping skill note (diff board 6 against origin/develop) - adoption is visible in agent logs, but no baseline means unknown
source: JengoWork task 5865 (experiment-gate verdict for 2026-09-29-fix-jengo-live-meeting-trunk-branch), 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [experiment-gate, verdict, refinement-skill, jengo-live-meeting, git, agent-logs]
relevance_to_jengo: a skill note that says "use branch X, not the checked-out branch" is judged by which ref sessions actually name in their git history commands; a clean adoption number still cannot show the old miss rate.
---

# Judging 2026-09-29-fix-jengo-live-meeting-trunk-branch

1. **Metric:** agent-log `tool_use` lines that run `git diff|log|merge-base|rev-list|show` and name `jengo-live-meeting`, 2026-10-04..18: 193 sessions, 174 (90%) name `origin/develop`. The rest use plain `HEAD`/worktree commands or a different ref; mentions of master/main alongside are mostly comparisons (the skill itself says master is 11 commits behind).
2. **No baseline:** the note landed 2026-09-29 (after task 4550 missed a merged fix on the stale master tree); logs start 2026-10-04. Also CLAUDE.md/other notes may have steered the same way. Verdict `unknown`.
3. **Not counted:** whether a merged-but-undeployed fix was ever missed again - no case found, but absence is weak evidence.

Related: `experiment-gate-claude-md-lane-path-verdict-no-baseline-unknown-response-body-signature-5866.md`.

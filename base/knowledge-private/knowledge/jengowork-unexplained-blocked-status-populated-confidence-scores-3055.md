---
name: jengowork-unexplained-blocked-status-populated-confidence-scores-3055
description: a JengoWork task can arrive at status=blocked with ZERO comments, no dependency evidence, yet implementation_confidence/review_confidence already non-null as if a prior implement+review pass ran — treat as a data-integrity anomaly, investigate live rather than honoring it as an AUTO-BLOCKED terminal state
metadata:
  type: project
---

Task 3055 (a client Insights, "favicon B symbol illegible") arrived at status `blocked` with
**zero comments** — not the documented AUTO-BLOCKED pattern (a watchdog comment literally
containing `[AUTO-BLOCKED]`), just a bare status with no trail explaining it. Stranger still:
`implementation_confidence` (70) and `review_confidence` (70) were already non-null, which
normally only happens after a TODO-stage session AND a REVIEW-stage session have both run and
scored their own work. No PR existed anywhere (checked comments, `gh pr list --search`,
`git worktree list`) and no dependency (`task 3053`, cited in the description as the asset
source) actually gated the work — the referenced attachment was independently downloadable
regardless of task 3053's own implementation status.

Best-guess root cause (unconfirmed): a templated/batch task-filing pass (this task was filed
from a meeting transcript alongside several siblings, e.g. 3053) or an earlier interrupted
session wrote status/score fields without ever completing the comment-and-PR trail the rest of
the pipeline expects. Whatever the mechanism, the state is internally inconsistent — a real
`[AUTO-BLOCKED]` marker or a real completed implement+review pass would each leave a comment
trail, and neither did.

**Handling used, worth reusing:** the existing AUTO-BLOCKED HARD-STOP protocol only requires
honoring `blocked` when a literal `[AUTO-BLOCKED]` marker comment exists. Absent that marker,
treat an unexplained `blocked`+zero-comments+populated-scores task as an anomaly to investigate,
not a terminal state to silently honor — check (a) the task's own description/comments for any
prose-declared predecessor, (b) whether the cited predecessor actually gates the work or is
merely a cross-reference, (c) whether any PR/worktree evidence exists anywhere. If investigation
turns up no real blocker, proceed with implementation and say so explicitly in the closing
ClickUp comment (state plainly: found blocked with no explanation, investigated, no real
blocker found, proceeding) so a human reviewing the task has the reasoning on record rather than
a silent status flip.

Separately on the same task: the description text itself had a color-name mismatch (said
"yellow" throughout while the title, the live site, and the attached emblem asset all pointed to
"blue") — trust the title + live/ground-truth evidence over an internally-inconsistent
description body when they conflict, rather than either blocking on the ambiguity or picking
the wrong reading.

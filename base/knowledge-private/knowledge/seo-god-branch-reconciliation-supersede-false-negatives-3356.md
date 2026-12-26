---
name: seo-god-branch-reconciliation-supersede-false-negatives-3356
description: A prior refinement's "genuine unmerged, needs a real merge" verdict on a dangling branch can be a false negative from checking only one exact file path; always broaden to a keyword ls-tree search before merging
metadata:
  type: project
---

Task 3356 (SEO God, reconcile 47 branches ahead of develop with no open PR) shipped a
refinement comment that had already sorted 5 branches into SUPERSEDE (confirmed) and 4 into
"NOT found on develop, likely genuine unmerged" based on checking one specific file path each
(e.g. `backend/SEOGod.Services/AI/ContentPipelineService.cs` missing => assumed unmerged).

Two of those four ("genuine unmerged") turned out to be false negatives on execution:
- `feat/869eja1bg-multi-pass-pipeline` — develop's equivalent service lives at
  `backend/SEOGod.Services/AI/Pipeline/ContentPipelineService.cs` (a `Pipeline/` subdirectory
  the original check never looked in), shipped via PR #684 [568], with its own migration,
  tests, and frontend progress component.
- `feat/869eja3dd-outcome-dashboard` — develop's equivalent feature uses completely different
  class names (`OutcomesController`/`OutcomeEvent`/`OutcomesPanel.tsx` vs. the branch's
  `ConversionsController`/`ConversionTracking`/`OutcomesDashboardPage.tsx`), shipped via PR #670
  [551]. A single unrelated-looking hit (`ConversionPass.cs`, an internal pipeline step) had
  been dismissed as coincidence in the original refinement, masking the real match.

Only 2 of the original 4 "genuine unmerged" candidates were actually still unmerged
(`feature/746-meta-tag-conflict-detector`, `feature/350-gsc-connect-error-feedback`) and got
real merge PRs (#883, #882).

**Why:** This is a fast-moving repo (180-250+ commits ahead of most dangling branches within
weeks) where the same feature is frequently reimplemented under a different file path or class
naming convention by a later task. A single `git show origin/develop:<exact-path>` check only
proves that one path is absent — it says nothing about whether the *scope* was rebuilt
elsewhere. This repo's commit message convention (`[taskId]` or `(#PR)` suffixes) makes
`git log origin/develop --oneline --grep "<id>"` and a broad
`git ls-tree -r origin/develop --name-only | grep -iE "<topic-keyword>"` far more reliable
signals than a single path check, because they surface renamed/reorganized reimplementations a
path-only check misses entirely.

**How to apply:** Before merging ANY branch a prior refinement or triage pass labeled "genuine
unmerged" / "not found on develop", re-verify with a keyword-based `ls-tree` search across the
whole tree (not just the branch's own file paths) and a commit-message grep for the task's own
ID, even if the refinement already did a file-existence check. Only proceed to the real
merge-and-open-a-PR path once a broad keyword search also comes up empty. This caught 2 of 4
in this exact task, which would otherwise have produced two large, entirely redundant PRs on
top of already-shipped features. See [[seo-god-audit-checker-architecture-3374]] for a related
pattern of this repo's audit-checker pipeline being extended by many small per-task PRs, which
is exactly the kind of churn that makes an old branch's exact file paths go stale fast.

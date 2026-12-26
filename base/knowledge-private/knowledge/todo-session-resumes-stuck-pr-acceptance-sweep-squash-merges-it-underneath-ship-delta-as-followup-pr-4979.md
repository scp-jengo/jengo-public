---
name: todo-session-resumes-stuck-pr-acceptance-sweep-squash-merges-it-underneath-ship-delta-as-followup-pr-4979
description: "Task 4979 (portable repo inventory): a TODO session resumed a stuck draft PR; 30 minutes later the 'Acceptance-run' unstick sweep squash-merged the PR and moved the task to acceptance. Commits pushed to the branch after the merge head never reach main. Recipe to detect it and ship only the delta as a follow-up PR without touching the task status."
metadata:
  type: feedback
---

# TODO session resumes a stuck PR while the acceptance sweep merges it underneath (task 4979, 2026-10-13)

## What happened
- 12:26 the owner's account posted "Stuck in busy since 10-05 ... moving back to todo, RESUME from PR #16" (unstick sweep). A TODO session started from that comment.
- The PR (<github-org>/jengo-knowledge-private #16, trunk-only repo, base `main`) was an open draft with 3 commits and one uncommitted 8-day-old change in the worktree. The session merged main, re-measured the dev server, extended the tool, refreshed the doc.
- 12:56 a second actor ("Acceptance-run 13-10", posts under the shared API key as the owner) merged main into the branch (43f7926), reviewed, **squash-merged #16 (dcbebec)**, set review/test confidence 85/80 and moved the task todo -> busy -> review -> testing -> acceptance within 90 seconds.
- The session's own `git push` was then rejected (remote branch had the sweep's merge commit); after merging it and pushing, the branch tip was 2 merge commits and 2 real commits **past** the merged head. `gh pr view 16` said MERGED, `headRefOid` = the sweep's 43f7926, not the session's tip. Nothing the session did after 12:56 was on main.

## Why it is easy to miss
- Step 0 saw the PR OPEN and the task in `todo`; nothing says a sweep may finish the task within the hour.
- `git push` of a branch whose PR is merged still succeeds (if fast-forward) and the branch keeps tracking, so everything looks pushed.
- The pre-post race re-check (GET task + comments before every comment/PUT) is what exposed it: status was `acceptance`, confidence fields already set, three new comments from the owner's account.

## Recipe that worked
1. `gh pr view <N> --json state,mergedAt,headRefOid,mergeCommit` before finalizing; if MERGED, compare `headRefOid` with your tip.
2. Prove the delta is yours: `git diff origin/main <your tip> --stat -- <paths you touched>` must list exactly your later work, and `git diff <mergeCommit> <headRefOid> -- <same paths>` must be empty (squash content == the head the sweep merged).
3. New worktree off `origin/main` (`feature/<task>-followup-...`), `git checkout <your tip> -- <those paths>`, handle deletes/renames by hand, run the checks, push, open a NEW PR describing it as a follow-up to the merged one.
4. Do **not** regress the task: status is already past `review`, so leave it (here `acceptance`). Post one comment with the new PR link, update your own stage-owned score field only (`implementation_confidence`, say old -> new and why), and re-GET to confirm.
5. For a trunk-only knowledge repo whose shared base clone has diverged (`<jengo-root>\jengo-knowledge-private`: 498 ahead / 780 behind origin/main on 2026-10-13), write wrap-up files via a scratch worktree off origin/main and push `HEAD:main`.

## Side facts from the same task
- `git credential fill` (protocol=https host=github.com) returned a working <ci-account> token while the gh keyring accounts were all invalid and `GH_TOKEN` pointed at <ambient-account>; use it as an inline `GH_TOKEN` for `gh pr` calls, never print it.
- A string literal `"\/"` in Python 3.12 raises SyntaxWarning (invalid escape); `python -W error` on a smoke run catches it before a result file is written.
- Comparing the old 4806 script with its portable successor on the same roots (same day) is a cleaner regression test than quoting last week's baseline: both gave 103 base clones / 548 worktrees at depth 1; the old one prints 69 "distinct remotes" because it counts the no-remote bucket, the new one 68 + 3.

- Own slip in the same wrap-up: a Python loop that stripped conflict markers from four append-only logs validated the JSON files inside the loop; insights.jsonl already holds 56 old invalid lines, so the validation raised, the loop stopped before `reflection.log.md`, and the next shell line (not chained with `&&`) committed and pushed that file with markers in it. Fixed one commit later (c18d313). Strip markers from all files first, validate afterwards, and chain the commit behind the validation; `git grep -n '^<<<<<<<'` on the staged tree before every push.

Related: [[inventory-script-distinct-remotes-counts-no-remote-bucket-off-by-one-4806]], [[jengo-repo-consolidation-analysis-4806-virtual-super-repo-recommendation]], [[debate-thermometer-translation-3799-owner-moved-to-acceptance-mid-session-llm-json-shape-guard]], [[predecessor-pr-object-stays-open-content-already-merged-via-squash-397]].

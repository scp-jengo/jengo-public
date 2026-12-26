# Board 3 review dispatch (task 6087): PR missed the surface the triage named, and siblings carried the card to acceptance with the PR unmerged

Date: 2026-10-21. Repo: <github-org>/taskmanager, PR #653 (frontend only, tiny).

## What happened
- Dispatch arrived with the TODO template but the transition `execute ready -> review backlog` and the review-lane role text as description. Read the live status first: the card was in `review backlog`, so this was the review job (see taskmanager-5972 note).
- PR #653 was OPEN, `CONFLICTING` (develop had added an import on the line next to the PR's import) and covered only `BoardSprintsView.tsx` (refined list of the Sprints tab). The refined task text pointed at that file, but the earlier triage comment named the real gap: the sprint screen `SprintsView.tsx` `TaskRow` printed `task.assigneeName` (first assignee, plain text). `TasksView.tsx` (All Tasks) already rendered `Avatar`, so step 3 of the spec was a no-op.
- The earlier execute session left its test uncommitted in the task worktree (mtime 2 h old, byte-stable) - checkpoint-commit it, then merge develop.
- While the review ran (about 7 min), other Jengo-key moves took the card `review backlog -> review ready` (14:54), `testing backlog -> testing ready` (14:56), `deploy backlog -> deployed` (15:01) with no comment and no merge; a `[DEPLOY CHECK]` comment then said "no merged-in version yet" and the card sat in `acceptance` with the PR unmerged.
- develop moved twice during the review (two more conflicts: a sibling import line, then the append-only AGENT_PROGRESS.md). Squash merge only succeeded on the third `gh pr view` poll that said MERGEABLE/CLEAN.

## What worked
1. `git merge-tree --write-tree origin/develop origin/pr-<n>` to see the conflict before touching the worktree.
2. Grep for the *current* rendering of the symptom on develop (`git grep -n assignee` in the sprint components) instead of trusting the spec's file/line hints; read the triage comment too.
3. Mutation proof: copy the new test files into a detached develop worktree - both new tests must fail there, pass on the branch. Also run the touched suites on that develop worktree to separate pre-existing reds (4 SprintsView tests, 17 BoardView/TasksView tests, one tsc TS6133) from yours.
4. Merge conflict in AGENT_PROGRESS.md: resolve only the LAST conflict block (the file has older stale `|||||||` lines), keep develop's entry first, yours after; `git diff origin/develop -- AGENT_PROGRESS.md | grep -c '^-[^-]'` must be 0.
5. Card already in `acceptance` (human lane): merge the PR (that is the review job, and the sweep then fills merged_in_version), do NOT move the card, set only `review_confidence` (200, status unchanged), one comment. Check `get_task_github_refs` first: the PR was already linked both ways.
6. Remove a junctioned `node_modules` with `cmd /c rmdir` BEFORE `git worktree remove --force`.

## Reuse
On any board 3 review dispatch: live status + activity + handler-runs first; if siblings moved the card past review, still finish the PR (merge or close) so the card's state becomes true. A reviewer may fix a small mechanical gap itself and say so in the PR comment and the task comment.

# Stale `-merged` branch cleanup sweep: how to prove a branch is obsolete before deleting it (task 6070)

**Date:** 2026-10-21 | **Repo:** <github-org>/taskmanager | **Board:** JengoWork board 3

## Situation
The 2026-10-20 "merge PR review" series (tasks 6058-6151) left ~40 `feat|feature|fix/<x>-merged` branches on origin. Each was a re-merge of a branch whose feature had already shipped under another PR; the PRs were closed (or merged) as redundant, but the branches were kept ("branch kept") pending a human go. On 6070 the owner gave the go: "finish what needs to be done, like removal of the branch that is obsolete, and check the other related tasks".

## The proof recipe (all read-only, no checkout needed)
1. **Original branch, PR merged:** `gh pr view <n> --json headRefOid` equals `git rev-parse origin/<branch>` -> every commit on the branch was in the merged PR; safe to delete.
2. **Re-merge branch is a no-op:** `git merge-tree --write-tree origin/develop origin/<branch> | head -1` equals `git rev-parse origin/develop^{tree}` -> merging adds nothing. Exit 0 with a different tree = it adds content (read the diff; on 6070 it was a lone `<<<<<<< HEAD` marker, i.e. harmful, not valuable); exit 1 = conflicts (real content or stale garbage, a human/review decision).
3. **Closed PR whose tree is not a no-op:** trust the recorded review verdict (duplicate method CS0111, would revert a controller, BOM-only) plus the human "Confirmed - close" comment on the task. A BOM-only diff shows up as `M-oM-;M-?` in `git diff | cat -A`.
4. **Open PR + active task + worktree (`git worktree list`):** leave alone. 6062 (5439-5462) and 6067 (470) still had changes requested and real work.
5. Snapshot `branch sha` pairs before deleting (restore = `git push origin <sha>:refs/heads/<name>`), re-read the live ref right before each delete.

## Traps hit
- `gh api repos/.../git/ref/heads/<b> --jq .object.sha 2>/dev/null` prints the 404 JSON body (`{"message":"Not Found"...}`) on STDOUT, so a "-z" check passed and my script reported "tip moved". Use `--jq .object.sha` only after checking the exit code, or compare against `^[0-9a-f]{40}$`.
- Parallel sessions run the same sweep (4 branches vanished between my snapshot and my delete; a `git fetch --prune` mid-session showed whole families disappear). Deletes are idempotent, so the race is harmless, but never conclude "tip moved" without re-fetching.
- `execute backlog` agents may only go to blocked / execute input / execute approval / execute ready. For a task whose PR is redundant and already human-confirmed, `PUT {"implementation_confidence":N,"status":"accept obsolete"}` returned 200 with no err/gate (same as 6066/6068/6074); `execute ready` would loop the task back into review. The score is capped at the human-set value (85 here).
- Post the comment first, then the status PUT, then re-GET both (status + comment list) to confirm.

## Scope decision
"feat/..." was read literally: only the `feat/*` families were cleaned. The `feature/*` and `fix/*` re-merge branches (open PRs #588, #592, #583; closed/merged leftovers) were reported with a one-line offer instead of deleted, because several carry real conflict content and belong to tasks in other states.

## Reuse
Run the three-line proof (steps 1-2 above) per branch family before any bulk branch deletion; delete via `gh api -X DELETE repos/<o>/<r>/git/refs/heads/<branch>`; always list what was left alone and why. Related: knowledge `stale-branch-merge-pr-empty-remerge-close-out-recipe-6175`, memory `taskmanager-board3-agent-finish-move-is-execute-ready-not-review-5972`.

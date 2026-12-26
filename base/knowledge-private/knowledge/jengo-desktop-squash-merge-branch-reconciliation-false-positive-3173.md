# Branch-reconciliation scanner false positive: squash-merged branches look "unmerged"

Task 3173 (Jengo Desktop) flagged `feat/enrollment-consent` as 4 commits ahead / 32
behind `develop` with no open PR — the scanner's standard "at risk of being silently
lost" signature. Investigation showed the opposite: the branch's exact head commit
(`1efecf0`) is `headRefOid` of PR #4, which shows `state: MERGED`, merged 2026-08-23.

## Mechanism

GitHub's **squash merge** collapses a whole PR into ONE new commit on the base branch,
whose sole parent is the base branch's tip at merge time — the original branch's commits
(including its own tip) are never literal ancestors of the base branch afterward.
`git merge-base --is-ancestor <mergeCommitOid> origin/develop` returns true;
`git merge-base --is-ancestor <branchTipOid> origin/develop` returns false, even though
the content is fully present. A naive ahead/behind count (or any ancestor-only merged
check) on the ORIGINAL branch ref reads this as "still unmerged" forever, because
squash-merge intentionally severs that ancestry — and the branch ref itself survives
if GitHub's "automatically delete head branches" repo setting is off (or was off at
merge time).

## Verification recipe (reusable)

1. `gh pr list --repo <owner>/<repo> --state all --search "<branch>"` (or a full
   `--limit 50` sweep by `headRefName`) to find the PR that used this exact branch name.
2. `gh pr view <N> --json state,mergedAt,headRefOid,mergeCommit` — if `state: MERGED`
   and `headRefOid` equals the branch's current tip, the branch was fully absorbed.
3. `git merge-base --is-ancestor <mergeCommit.oid> origin/<base>` → true confirms the
   squash commit really landed (don't stop at the PR API saying "MERGED" alone — verify
   against the live ref).
4. Spot-diff 2-3 of the changed files between the stale branch tip and the base branch's
   current version — expect the base branch's version to be a superset (later PRs built
   on top), not a divergent/different implementation. This also rules out the "PR merged
   a different-but-overlapping version" edge case.
5. Delete the branch (`git push <remote> --delete <branch>`) — safe, since the merge
   commit chain already carries everything.

## Implications for Jengo

Any branch-reconciliation task whose repo does squash-merges (check repo settings, or
just try the PR-search above first) needs this check BEFORE treating "ahead of develop,
no open PR" as real orphaned work. Don't trust the scanner's own ahead/behind framing —
it's a plain git ref comparison with no knowledge of PR history or squash semantics.
This is a pure git/GitHub API fact-check, not a judgment call — resolve it directly in
the same session (delete + document) rather than writing a merge/abandon spec, per
[[backlog-reconcile-ticket-vs-code-execute-directly-not-spec-3004]].

## Actionable takeaway

Teach the branch-reconciliation scanner itself (jengo-agi) to do step 1-3 above BEFORE
opening a task — a repo-side fix would eliminate this whole false-positive class instead
of relying on every dispatched session to re-derive it. Filed as a candidate improvement,
not yet implemented (out of scope for a single-branch reconciliation task).

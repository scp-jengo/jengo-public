# Watchdog: rate-limited dispatches inflate the loop count, and a session that died right after pushing a draft PR

Task: watchdog-5511 (passwordmanager, "Phase 0: protected production deploy"), 2026-10-14.

## What the loop actually was

"Processed 3 times, still todo" looked like a stuck task. It was not a task defect:

| Dispatch | Log | What happened |
|---|---|---|
| 1-3 (19:44, 20:14, 20:45 UTC) | 7.6 KB each, `Status: RATE_LIMITED`, result "You've hit your session limit" | Zero work. Each counted toward ProcessCount. |
| 4 (22:51 UTC) | **no log at all** | Real work: worktree, 2 commits, branch pushed, draft PR #93, a "Started" comment. Then the session ended before the PR was finished (body still "WIP", PR still draft, task still `todo`, no summary comment, no status move). |

The 4th session's log does not exist because the agent log is written when the process exits; a killed or
crashed session writes nothing. So `grep -l "<task title>" logs/*.log` only finds the rate-limit stubs, and
a diagnosis that stops there concludes "nobody ever attempted this". The evidence of the real attempt is
the worktree (`git worktree list`, `git log`), the pushed branch and the open draft PR.

## Diagnostic shortcut

1. `ls -l` the logs that mention the task. Several ~7-8 KB logs with `RATE_LIMITED` = quota, not a task problem. Do not try to fix the task description.
2. Then look for the work itself, in this order: worktree (clean/dirty, last commit time vs now, any live process whose command line names it), pushed branch, PRs on the CORRECT account.
3. If a complete draft PR exists and no process is touching the worktree: finish it (this is STEP 1.6a, with the additional cases below).

## Finishing a draft PR a dead session left behind

- Merge fresh `origin/develop` first (never rebase). Only `AGENT_PROGRESS.md` conflicted; keep the other sessions' entries, drop only your own WIP stub, then append the final entry at the end (pure addition, 0 `-` lines).
- Re-verify with the pipeline the PR ships, not just unit tests: the deploy script was run end to end on the merged tree against a sandbox service (npm build, publish, backend tests, zip, deploy, /health). That is stronger evidence than "tests pass" for a deploy-tooling PR.
- Rewrite the WIP PR body into the final one (what changed, evidence, what is NOT verified, decisions for the owner), `gh pr ready`, confirm `mergeStateStatus: CLEAN`.

## Traps hit in this session

- `gh` default `GH_TOKEN` is `<ambient-account>`; on `owner/*` repos `gh pr list` returns an empty list and `gh pr view` says "Could not resolve to a Repository". Use the vault PAT (see the gh/owner memory note). Already known; it cost the first diagnosis step again.
- JengoWork board for passwordmanager (list 12): `todo -> review` is refused ("transition ... not in the allowed transitions configured for this lane"). Route is `todo -> busy -> (comment written AFTER the move to busy) -> review`. A comment posted before moving to busy does not satisfy the gate ("a comment written by someone else does not count" also applies to timing). `implementation_confidence` was accepted on the first PUT.
- A `curl ... | python -c "json.load(sys.stdin)"` on the PUT response intermittently saw empty stdin on this host; writing the response with `-o file` and parsing the file was reliable.

## Related, but a different (self-replacing deploy agent) lesson

When a PR rewrites the script that a scheduled task runs, the first scheduled run after the merge still executes the OLD code already loaded in memory (it syncs the checkout, then carries on with the old functions). For a build agent that deployed develop straight to production, that means the merge commit itself still goes to production once. The PR README now says so ("Switching over"): disable the scheduled task before merging, pull the agent clone, re-enable.

## Links

- `watchdog-step1-6-misses-committed-and-pushed-open-pr.md` (the base pattern this extends)
- `jengo-agi-rate-limit-bare-phrase-false-positive-44-mislabels-4104.md` (rate-limit detection side)
- `watchdog-live-concurrent-session-detection-before-worktree-edit.md` (liveness check used before touching the worktree)

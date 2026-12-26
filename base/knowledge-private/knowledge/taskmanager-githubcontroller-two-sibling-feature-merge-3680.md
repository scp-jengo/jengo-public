---
title: Reviewing a PR that extends a shared DTO/controller after a sibling feature landed on the same file requires recombining both features, not just resolving text conflicts
source: JengoWork task 3680 (board 3, "Scope TaskManager's GitHub branch/PR panel per board via RepoWatch"), PR #132, reviewed against sibling task 3729 (PR #124, manual GitHub PR/file references)
type: pattern
date_integrated: 2026-09-19
tags: [taskmanager, jengowork, review, merge-conflict, stacked-feature, dto-extension, github-panel]
relevance_to_jengo: A concrete instance of the review checklist's SCOPE CHECK / stacked-PR-on-merged-predecessor family, specific to two sibling tasks that both extend the SAME shared response DTO/controller from different angles rather than the more common "one task extends, one task is unrelated" shape.
---

# TaskManager GitHubController: two sibling tasks both extended the same DTO — review had to merge features, not just text

## Core Claims

1. **Two independently-scoped tasks extending the same shared record (`GitHubResult`) are a
   distinct, higher-risk shape than an ordinary AGENT_PROGRESS.md pure-addition conflict.**
   Task 3680 (per-board RepoWatch owner/repo resolution) and task 3729 (manual PR/file
   references, merged to develop first via PR #124 while 3680's branch sat in review) both
   touched `GitHubController.GetTaskGitHub`'s early-return logic and the `GitHubResult`
   record's field list. Git flagged real conflicts in `GitHubController.cs` and
   `GitHubApiTests.cs` (not a clean auto-merge) because both sides edited the same lines —
   but resolving those conflicts correctly required understanding BOTH features' intent well
   enough to combine them (manual references must stay available with zero RepoWatch
   config; RepoWatch resolution must not gate the manual-references block), not just picking
   a side or splicing text.
2. **A renamed test helper on one side collides with an unrenamed caller merged in from the
   other side, and the resulting compile error would NOT be visible from the conflict
   markers alone.** Task 3680 renamed `CreateItemAsync(client, title) -> int` to
   `CreateBoardAndItemAsync(client, title) -> (int BoardId, int ItemId)` (needed a board
   reference for the new `CreateRepoWatchAsync` helper). That rename hunk did not conflict
   with develop's changes and auto-merged silently. Develop's task-3729 tests (merged into
   the same file via the OTHER conflict block, further down) still called
   `CreateItemAsync(client, title)` by its old name/signature — a call that would not compile
   post-merge. Nothing about the conflict markers pointed at this; it only surfaced by
   actually building the merged file (`dotnet build`) and reading the compiler error, not by
   inspecting the diff.
3. **A hardcoded config value written speculatively during implementation (a guessed
   deploy-server path) is worth correcting during a review's merge-conflict pass, even when
   it wasn't the reason for the conflict.** The self-heal seed row in `Program.cs` used
   `LocalPath = "E:/projects/taskmanager"` — a guess with no basis in any existing
   convention. `taskmanager-deploy-location-appsettings-local-hand-maintained-1732.md`
   already documents the real physical deploy path (`C:/stores/taskmanager/app` on
   <server-ip>). The wrong path's blast radius was low (the commit-churn background
   sweep catches and logs per-watch failures, never crashes — see
   `RepoWatchBackgroundService.RunOnceAsync`), so this alone would not have justified a
   CHANGES REQUESTED verdict, but it was a one-line fix sitting right in the hunk already
   being edited to resolve the merge, so it went in during the same review pass instead of
   being left for a future task to notice.

## Architecture / Mechanism

```
develop timeline:              task 3680 branch timeline:
  ...                            branch cut from develop (pre-3729)
  task 3729 PR #124 merges        (adds GitHubResult.ManualPullRequests/ManualFiles,
    (manual refs feature)          CreateGitHubClient helper, AddReference/DeleteReference
  ...                             endpoints, renames nothing)
                                  task 3680 work: adds RepoWatch.GitHubRepo resolution,
                                    renames CreateItemAsync -> CreateBoardAndItemAsync
                                    in GitHubApiTests.cs (own test file, own helper)
                                  PR #132 opened, review dispatched
review session:
  git merge origin/develop --no-edit   # CONFLICTING in GitHubController.cs, GitHubApiTests.cs,
                                        # Program.cs, AGENT_PROGRESS.md (4 files)
  # GitHubController.cs: combine both — manual-references block stays gated only on
  #   `token`, auto-discovery block additionally resolves owner/repo from RepoWatch and
  #   gates on THAT too; both write into the same `GitHubResult(...)` positional record.
  # GitHubApiTests.cs: keep 3680's new tests AND 3729's new tests; fix 3729's tests'
  #   calls from `CreateItemAsync(client, title)` to
  #   `var (_, itemId) = await CreateBoardAndItemAsync(client, title);`
  # Program.cs / AGENT_PROGRESS.md: pure-addition, keep both self-heal blocks / both entries.
  dotnet build   # only this step actually surfaces the stale CreateItemAsync call
  dotnet test    # 317/317 on the combined head — re-verify, don't trust either PR's own claim
```

## Implications for Jengo

- When a review's `compare/<base>...<head>` shows `status: diverged` (not just `behind`) and
  the PR's own diff touches a controller/DTO also touched by a same-area sibling task, expect
  the merge to require FEATURE-level reasoning, not just conflict-marker resolution. Read both
  features' intent from their own task descriptions before resolving, not just from the diff
  text in front of you.
- A conflict-free merge is not proof of a compiling merge. Any merge that touches test helper
  signatures (rename, arity change, return-type change) needs an actual `dotnet build`/`tsc`
  pass on the merged head before committing — a caller merged in from the other side of the
  conflict can reference the pre-rename name with zero conflict marker to flag it.
- While already inside a merge-conflict hunk for unrelated reasons, it's low-cost and worth it
  to fix an adjacent, already-known-wrong hardcoded value in the same hunk (here: the seed
  row's `LocalPath`) rather than leaving a known gap for a future session to rediscover from
  scratch — but only when it doesn't expand the review's actual scope or risk (this one was a
  single string literal with a documented correct value already sitting in memory).

## Actionable Takeaways

1. Before resolving a CONFLICTING PR, check `gh pr list --repo <owner/repo> --state open
   --json baseRefName,number` / the worktree pool for same-repo sibling tasks that touched the
   same controller/DTO — read THEIR task description too, not just the PR you were dispatched
   to review, so the merge combines two real features correctly instead of guessing from text
   alone.
2. After resolving conflicts in a file containing test helpers, grep the WHOLE merged file
   (not just the resolved hunks) for calls to any helper whose signature changed on either
   side — a rename/arity change with zero conflict marker is exactly the case a text-only
   review misses.
3. `dotnet build`/`npm run build` on the merged head is mandatory before committing a merge
   commit that touches test infrastructure, even when git reports the merge as textually
   clean everywhere except the hunks you already hand-resolved.

## Connections to Existing Knowledge

- `taskmanager-githubapitests-overwrite-stale-existence-check-3680.md` — same task's own
  implementation session, a different mistake (Write-time overwrite of a pre-existing file
  from an EARLIER sibling merge, task 1732/PR #121). This doc covers the REVIEW session's
  encounter with a SECOND, LATER sibling merge (task 3729/PR #124) landing during review.
- `taskmanager-deploy-location-appsettings-local-hand-maintained-1732.md` — source of the
  correct `C:/stores/taskmanager/app` deploy path used to fix the seed row during this merge.
- The main review checklist's SCOPE CHECK / STACKED-PR-ON-MERGED-PREDECESSOR-STALE-DIFF-CHECK
  entries already cover "a predecessor's content lands stale in `gh pr diff`" — this is the
  sibling case where the predecessor is a genuinely different feature on the SAME file rather
  than an earlier phase of the SAME task chain.

# Jengo Live Meeting 4319: two leftover "unmerged" connector branches were already fully on develop - discarded

**Task:** 4319 (branch-reconciliation cleanup, <github-org>/jengo-live-meeting). The ticket sat for 9 days (210 comments) with two branches
flagged "unmerged, ahead of develop, no open PR" and a prior "delete or keep?" question. the owner finally answered 2026-10-04:
"analyse what exactly the changes are ... integrate via this branch / a new PR / a new branch, or discard if it adds no value".
That reply is a delegation of the decision, not a request for more questions.

## What the "ahead" count hid
| Branch | Ahead / behind | Reality |
|---|---|---|
| `feat/mcp-connector-on-develop` | 1 / 86 | `git patch-id --stable` identical to the commit merged as PR #56 (`6803577`). It was the first copy of the same change; the `-v2` branch was merged instead. |
| `feat/chatgpt-mcp-connector` | 6 / 178 | Old master-line twin. 3 commits = the same connector + two reverse-proxy follow-ups (X-Forwarded-Host, publicBase scoped to meet.example.com) - both already on develop, plus hardening from PR #63. 1 commit = "sync deployed state" (drafts, proposals, task linking) - every route/function already on develop. 2 commits = dev-server watchdog snapshot. |

## How it was proven (reusable recipe)
1. `git rev-list --left-right --count develop...branch` + `git merge-base` date: a merge-base months old and 100+ behind = a parallel line, not a small delta.
2. `git patch-id --stable` on the branch commit vs the merged PR's commit (branch of the PR is gone - take the SHA from `git log develop`). Equal = same change.
3. For a big diverged branch: collect `+` lines of `git diff merge-base branch -- server.js lib public package.json`; check route/function NAMES against a concat of develop's server.js/lib/public/mcp (81/81 found); skim the verbatim-missing remainder (188 lines were refactors or the #63 security hardening, e.g. the "Recovered client" registry path removed on purpose).
4. For non-app files (here `ops/watchdog.ps1`, `services.json`): ask where the LIVE copy is. `C:\ops\watchdog` is in no git repo, but `jengo-registry-machine/ops/dev-server/watchdog/` has versioned it since task 3832 - and the live one has long outgrown the branch snapshot (hung detection, task alerts, disk maintenance). The snapshot was committed into the app repo only because that repo was checked out on the dev server.
5. Before deleting: `gh pr list --state all --head <branch>` empty, tip SHA == the analysed SHA, no worktree. Delete with `gh api -X DELETE repos/<r>/git/refs/heads/<b>`, read back 404, write the tip SHAs in the ticket comment (`git push origin <sha>:refs/heads/<b>` restores).

## Process traps hit
- Ambient `GH_TOKEN` was <ambient-account>: `gh pr list --search` returned a silent `[]` on this <ci-account> repo. Fixed with vault (see [[gh-token-env-var-overrides-gh-auth-switch-per-bash-call]]).
- `todo -> review` is not an allowed lane move; `todo -> busy` first, then a comment, then `review` (gate `comment`). Already recorded in [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].
- The ticket looped because the re-scan reposts a comment each run and the score gate (review_confidence null) blocked every `testing` attempt; an agent that stops at "decision needed" without analysing the diff leaves the loop running until a human answers.

Related: [[branch-reconciliation-ahead-count-nonzero-yet-zero-loss-manual-merge-and-patchid-4695]], [[branch-reconciliation-partial-supersede-recover-one-commit-3746]], [[branch-reconciliation-verified-safe-cleanup-direct-backlog-execution-3628]].

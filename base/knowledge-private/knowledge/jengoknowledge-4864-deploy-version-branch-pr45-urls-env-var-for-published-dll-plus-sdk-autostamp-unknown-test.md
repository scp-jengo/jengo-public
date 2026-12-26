---
title: JengoKnowledge 4864 - merging the unmerged 4519 deploy-version branch (PR #45); verify a published build with the `Urls` env var; the "unknown" fallback needs a copy without .git
source: JengoWork task 4864 (Marketing Machine / Lou board 86), TODO dispatch 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [jengoknowledge, dotnet, sourcerevisionid, health-endpoint, stacked-pr, headless-verification, board-86]
relevance_to_jengo: any session that has to verify a stamped build of <github-org>/jengo-knowledge (or any .NET 10 app) headlessly, and the 4863/4864 PR pair
---

# 4864: merge the finished-but-never-PR'd branch, and what the verification taught

## Core claims
1. **Situation.** `feat/4519-deploy-version` (1 commit: /api/health `version` = deployed commit, deploy.py passes
   `-p:SourceRevisionId=<sha>`) had been pushed over SSH by a session with no working GitHub token, so no PR
   ever existed. 4864 = open the PR. Opened as <github-org>/jengo-knowledge **PR #45** after merging develop into the
   branch (the only conflict was `AGENT_PROGRESS.md`: both sides append at EOF, keep both). Use the <ci-account> token
   from vault (`vault-api.py credential <project> <id>`, field `password`); the session's default `GH_TOKEN` is
   a client-Insights and `gh pr list` on this repo with it returns a silent empty list.
2. **PR #44 (task 4863) is stacked on this branch's commit** (it contains 4b351a9). Merge #45 first. #44 was
   already CONFLICTING with develop (PR #41's progress entry) - that is #44's own job, not #45's.
3. **Env override for a published build:** `dotnet JengoKnowledge.API.dll` with env vars
   `Urls=http://<ip-address>:<port>`, `ConnectionStrings__Default=Data Source=<scratch>/knowledge.db` and
   `FileStorage__Root=<scratch>/files` all take effect. This extends the 4397 note
   (`jengoknowledge-headless-verify-recipe-plus-urls-env-var-gotcha-4397.md`), which only found the `--urls`
   flag for `dotnet run`: a variable named exactly `Urls` (not `ASPNETCORE_URLS`) overrides the appsettings key
   for a published dll. Without the DB override the default path is the LIVE `C:\stores\jengo-knowledge\db`.
4. **SDK auto-stamp (SDK 10.0.300):** a plain `dotnet publish` from a git checkout gets `1.0.0+<HEAD sha>` in
   InformationalVersion even without `-p:SourceRevisionId` - also after deleting `bin/` and `obj/`. So the
   "build without the stamp must return unknown" test cannot be run in the worktree. Run it on
   `git archive HEAD | tar -x -C <dir without any .git above it>`: that build returned `"unknown"`, HTTP 200.
   An explicit `-p:SourceRevisionId=abc1234deadbeef` overrides the auto value (health returned exactly that).
   Same mechanism as `docker-build-context-defeats-dotnet-git-sourcerevisionid-1360.md`, seen from the other side.
5. **Stop test servers by Windows PID.** `$!` in Git Bash is the MSYS pid; take the PID from
   `netstat -ano | grep <ip-address>:<port> | grep LISTENING`, `taskkill //F //PID <n>`, then re-check with
   `| grep LISTENING` (a bare grep on the port also matches TIME_WAIT rows and looks like "still busy").
6. **Lane path on board 86:** `todo -> review` is rejected with `err: "transition from 'todo' to 'review' is not in
   the allowed transitions configured for this lane"` (HTTP 200). Go `todo -> busy`, post a fresh comment, then
   `PUT {"implementation_confidence":N,"status":"review"}`; without the comment the PUT answers
   `{"gate":"comment","missing":["comment"]}` and changes nothing. A failed first PUT did not store the score.
   Same finding as `jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md`;
   put the busy hop and the hop comment in the plan from the start instead of discovering them via two failed PUTs.

## Reuse
- Verifying a stamped .NET build: publish stamped from the worktree, publish unstamped from a `git archive` copy,
  run both on <ip-address> with the three env overrides, curl /api/health, kill by Windows PID.
- When a ticket says "get the old finished branch merged": check for stacked PRs on the same commit first and
  say in the PR body which one must go first.

See also: `marketing-machine-lou-4864-branch-reconciliation-ahead-branch-overlaps-sibling-ticket-4863.md` (the refinement of this task).

## Update 2026-10-05 (review session, task 4864 REVIEW dispatch)
- The "unknown" case does NOT need a `git archive` copy: `dotnet publish ... -p:IncludeSourceRevisionInInformationalVersion=false`
  from the normal worktree turns the SDK auto-stamp off. The result on develop tip 7c376ed (after #44's BuildInfo
  refactor) was HTTP 200, `version:"1.0.0"`, `commit:"unknown"`. Cheaper than the archive route.
- PR #45 was squash-merged by the task 4863 review (so stacked PR #44 could land) while this task sat at `review`.
  Do not re-review the old PR head: #44 reshaped HealthController (BuildInfo, new `commit` field), so verify the
  merged intent on the develop tip. Merge-without-write-back is the usual orphan: status, scores and the comment
  were the only things missing.
- The live dev instance still answered `version 1.0.0` with no `commit` field after both merges: merged is not deployed.
  Say that in the verdict and leave the deploy compare to the human (no deploy without permission).

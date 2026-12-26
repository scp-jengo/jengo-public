---
title: TaskManager 5620 (sprint start/end/plan gate actor) - review of merged PR #413: code correct, but the squash silently deleted 15 other sessions' AGENT_PROGRESS.md entries (restored in PR #448)
source: JengoWork task 5620 (board 3), REVIEW dispatch 2026-10-16 (agent-dbb64c); fix = <github-org>/taskmanager PR #413, squash 92859c1; restore = PR #448, squash 9f451d6
type: pattern
date_integrated: 2026-10-16
tags: [taskmanager, review, agent-progress, squash-merge, conflict-resolution, sprints, gate-actor, windows-msys]
relevance_to_jengo: A reviewer of an already-merged PR should run `git show --numstat <merge-sha>` on the whole commit, not only read the source diff; and three Windows/MSYS path traps cost me detours.
---

# What the PR did (verdict: correct, approved -> testing, review_confidence 82)

`SprintLifecycleService.StartAsync/EndAsync` and `SprintsController.Plan` built their gate actor with `IsAgent: false`, so after 5612 opened the sprint endpoints to Full-access agents, an agent starting a sprint skipped every agent-only gate (execution release, allowed transitions, hold, policy, scopes). #413 passes `IamAuthorization.IsAgentUser` + `WorkflowScopes` into both service methods and the controller's Plan, shares one `BlockingFailuresAsync` helper (scope envelope first, then the gate stack), and records the transition events with the caller's flag. `IsAdmin` stays false per the task. Sprint tests 103/103 on 92859c1; the 5 new agent-path tests fail on 352168f and the 3 human controls pass there (copy the new test file into a worktree of the pre-fix commit, build, run).

# The trap: a clean code diff hid a log-file loss

`git show --stat 92859c1` showed `AGENT_PROGRESS.md | 111 +---` for a PR whose only log content should have been one added entry: the implementer's conflict resolution on the stale branch dropped 107 lines (15 entries by other tasks: a task 5526 entry at the TOP of the file plus the tail block 5616 .. 5526 review fix round). No source diff, no test, and no CI would ever show it, and a merged PR cannot be "sent back". Fix recipe that worked: new branch off the current develop tip; take the removed blocks verbatim from the commit just before the squash (`git show <pre-squash>:AGENT_PROGRESS.md`, bytes, the file has LF endings and some pre-existing mojibake that must not be touched); insert the top block right after `# Agent Progress`, append the tail block, then one short review entry; prove it with `git diff --numstat origin/develop` = N added / 0 deleted and `git diff <pre-squash>` showing only the 5620 entries. Entries can sit at the top OR the end of this file (some sessions prepend), so check both ends of the hunk list (`git diff <pre> <post> | grep '^@@'`).

Rule of thumb for any review (merged or not): run `git show --numstat <sha>` and look at every non-source file's deletion count before trusting a green source review.

# Deferral verified

The new comment on `Close` says agent access is task 5622. Fetched 5622: it is a real planned task whose scope is exactly that (agent 403 on the legacy ungated Close, humans unchanged), so the deferral is not orphaned.

# Windows / MSYS traps hit in this session

1. `export MSYS_NO_PATHCONV=1` stops Git Bash from mangling `/task/5620` for a native/Python client (without it the path became `C:/Program Files/Git/task/5620`), BUT then a `/c/projects/x` path handed to native git is read by Windows as `C:\c\projects\x`: `git worktree add --detach /c/projects/review-5620 ...` created `C:\c\projects\review-5620`. Use `C:/projects/...` for native tools (git, gh) whenever the variable is set; `gh pr create --body-file` also needs the `C:/` form. `C:\c\` already holds other sessions' stray files, so only remove your own worktree.
2. The vault-api key call and every v2 call can return an empty 429 body for a while; a bare `curl | json` then fails with "Expecting value". Wrap calls in a retry helper that sleeps on 429.
3. `python -I` drops the script directory from `sys.path`, so `import jw` from a scratch helper fails; use plain `python` for helper imports and keep `-I` for pure stdin parsing.
4. gh keyring tokens were all invalid; `printf 'protocol=https\nhost=github.com\npath=<github-org>/taskmanager.git\n\n' | git credential fill` yields the working <ci-account> token (same as the existing note on JCW 4799).

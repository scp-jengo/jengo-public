---
name: dev-server-disk-maintenance-and-watchdog-versioned-in-registry-machine-ops-3832
description: Where the dev server's disk-maintenance job, watchdog.ps1 and services.json now live in git (jengo-registry-machine, ops/dev-server/watchdog, PR #4 on main), plus the traps hit getting CRLF scripts and Task Scheduler XML into a repo
metadata:
  type: project
---

**Repo folder:** https://github.com/<github-org>/jengo-registry-machine/tree/main/ops/dev-server/watchdog
(PR #4, task 3832; the folder only exists on `main` once that PR merges, until then it is on branch `feat/3832-dev-server-disk-maintenance-in-repo`).
It mirrors `C:\ops\watchdog` on the dev server path-for-path: `disk-maintenance.ps1/.cmd`, `watchdog.ps1`, `services.json`, the exported tasks
`Jengo-Disk-Maintenance.task.xml` and `Jengo-Service-Watchdog.task.xml`, and a README (schedule, 15/10/5% thresholds, Event ID 9905, every retention rule, log
and manifest formats, check + reinstall commands). `C:\ops\watchdog\secrets\` (`*.token`) is deliberately not in it.

**State when done (2026-09-24):** the job had already run four times (21-24 Sep 05:00), `LastTaskResult 0`, one log line pair per day, ~7,000 manifest rows,
2 benign ERROR rows (PowerShell remoting proxy temp folders). C: sat at 17-19% free, so the flag file and Event ID 9905 have never fired. The repo copies hash-match the server files.
Supersedes the "never run yet" and "trunk is master" statements in [[dev-server-ops-scripts-untracked-c-ops-disk-maintenance-refinement-3832]].

**Reusable lessons**
- `jengo-registry-machine` has TWO live, diverged lines: `master` (agents' direct registry bookkeeping pushes, 202 commits since 1 Sep) and `main` (GitHub default,
  41 commits since 1 Sep, where PRs land). Merge-base is 2026-06-28, neither has `ops/`. The refinement doc said "direct push to master"; PR #3 (3831) and PR #4 (3832) target `main`,
  the default branch. Check `gh api repos/<github-org>/jengo-registry-machine --jq .default_branch` and open PRs, not an older note. If the owner wants the ops folder on `master`
  instead, it is one self-contained directory to cherry-pick.
- This host has `core.autocrlf=true` in the system gitconfig. Committing CRLF ops scripts normalises them to LF, so the repo SHA-256 would never equal the server file.
  Put `* -text` in a `.gitattributes` next to the files, then prove it on the staged blob: `git show :path | sha256sum` vs `sha256sum` of the live file.
- Task Scheduler XML round trip: `schtasks /Create /XML` needs a real UTF-16 file and fails ("unable to switch the encoding") on a UTF-8 one.
  `Register-ScheduledTask -Xml (Get-Content x.xml -Raw)` works on a UTF-8 text file **only if the declaration stays `encoding="UTF-16"`**; rewriting it to UTF-8 is rejected too.
  Verified by registering under a throwaway name and comparing the re-exported XML (apart from Date/URI), then deleting it.
- Git Bash rewrites `/Query`-style switches into paths (`C:/Program Files/Git/Query`); run `schtasks` from PowerShell.
- Two open PRs into the same folder: PR #3 owns `ops/dev-server/README.md` and creates `AGENT_PROGRESS.md`. Use a subfolder and skip the second `AGENT_PROGRESS.md`, or the later PR gets an add/add conflict.
- Do not run `grep -r` over `<jengo-root>` from the Bash tool: the worktree pool is huge and the call hung past the 120 s timeout. Use the Grep tool with a scoped path and glob.

# TaskManager 4822 review: PR #437 merged, 78 < 80 hold parks it in feedback, two verification traps (2026-10-18)

Context: REVIEW dispatch for Projects phase 2 (board sharing, link requests, restricted switch). the owner had answered "B"
on 4821, the earlier review round had fixed the one permission hole, and PR #437 was only waiting for a merge on a
branch that was current with develop (head e8f301b, MERGEABLE/CLEAN).

Outcome: squash-merged as 0195f81 (no PR had `baseRefName` = this branch, so `--delete-branch` was safe; the stacked
phase 3 PR #496 has base develop and needs its own develop merge). review_confidence 78, test_confidence 74.
`PUT status=testing` returned the 5265 hold: "held for human approval (review_confidence 78 < threshold 80)". The score
was not raised to pass. Posted a `**What I need from you:**` comment (approve the hold) and PUT `feedback` (board 3
`review` does not allow `needs input`; the PUT body had no `err`, live status re-read as feedback).

What the review actually checked (reusable for access-control PRs):
- Interdiff of the reviewed head vs the current head: `git diff <base>...<old>` and `...<new> --numstat` compared per
  file. Only one own-code commit had landed (the `canSetRestricted` prop after develop moved board switches out of
  BoardAccess); everything else was develop merges. Cheaper than re-reading 3.3k lines.
- Self-heal ordering: new `Boards.Restricted` ALTER (line ~831) sits before the first `db.Boards` LINQ (~1035); the
  `ProjectBoards.IsLinked` ALTER sits before `ProjectsMigration.ApplyAsync` (first ProjectBoards query). Grep line
  numbers of `db.<Entity>.` queries against the ALTER that adds the column.
- Red baseline: take the 39 red names from the PR run, run only those classes on a detached worktree of plain
  origin/develop, `diff` the sorted name lists -> identical (39 vs 39), so none are the PR's.
- Two-account browser run on the final head: `python -X utf8 scripts/verify-4822-sharing.py` (the script prints an
  arrow; plain `python` dies with a cp1252 UnicodeEncodeError mid-run). Instances need
  `dotnet run --no-build --no-launch-profile` (see dotnet-run-launchsettings-silently-overrides-aspnetcore-urls-756.md)
  or they bind 5230 and collide with other sessions.

Traps hit this session:
1. **A scratch dir named after the task can already hold last session's logs.** `C:/temp/t4822/test.log` existed from
   an earlier run (a different worktree path inside it, 1 red). Reading it before my own run finished looked like a
   result. Check the path inside the log and the mtime, or write to a timestamped directory.
2. **`( build; test ) &` inside a `run_in_background` Bash call finishes instantly.** The "completed (exit code 0)"
   notification belongs to the wrapper, not the build/test; the job kept running. Either run the real command as the
   background command, or poll the log for its own final line (`test exit N`).
3. **`Remove-Item $dir\*` is blocked as a protected path in the PowerShell tool.** Make a fresh timestamped directory
   instead of cleaning one.

Related: [[taskmanager-4822-timed-out-run-unpushed-merge-shared-origin-develop-moves-completion-evidence-github-retry]],
[[bash-run-in-background-trailing-commands-kills-child]].

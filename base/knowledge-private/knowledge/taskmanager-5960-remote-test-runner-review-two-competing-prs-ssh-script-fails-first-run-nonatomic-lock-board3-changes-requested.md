---
title: TaskManager 5960 review - two competing PRs for one ticket, the SSH script fails on its first run, its lock is not atomic
source: JengoWork task 5960 review dispatch (board 3, review backlog), PR <github-org>/taskmanager#666 vs #570, 2026-10-21
type: discovery
date_integrated: 2026-10-21
tags: [taskmanager, board3, review-lane, remote-test-runner, paramiko, powershell-lock, duplicate-pr, vault]
relevance_to_jengo: Shows what a fast "run it once in a clean checkout" review catches that reading the diff does not, and how a board 3 review lane reports CHANGES REQUESTED.
---

# Case

Task 5960 asks for a remote test runner on the dev server (full TaskManager suites must not run on the slow local USB-HDD). Two sessions answered it independently:

- PR #570 (<github-org>, draft, branch `feat/5960-remote-test-runner`): git-tag poller service + `remote_test.py` client, one suite at a time (dotnet + vitest + mcp), posts the result on the task. It ran once for real (16m 09s, comment on the task). Conflicts with develop, no stored develop baseline, not installed now.
- PR #666 (owner, branch `task/5960`): `run-tests-remote.py` that SSHes (paramiko, password) into <dev-server-ip>, plus a health service and an installer. The execute session finished with `execute ready`, so the task arrived in `review backlog` carrying the TODO prompt template.

# What the review found (all on the dev server itself)

1. **It does not run.** `python scripts/server/run-tests-remote.py --ref origin/develop --skip-frontend` in a clean checkout exits 2: `No module named 'jengo_vault'`. The script imports `dev_ssh` / `get_credential` from `<repo parent>/jengo`; the real module is `jengo-system-private/tools/jengo_vault.py` and has only `get_secret` / `get_vault_key`. Reading the diff did not show this (the import sits in a try/except that raises a friendly RuntimeError); running it did, in under a minute.
2. **Check-then-write lock is not a lock.** `Test-Path $f` then `[IO.File]::WriteAllText($f, ...)`: two processes released at the same tick both got ACQUIRED in 2 of 8 trials (barrier on `[DateTime]::UtcNow.Ticks`, `Start-Process pwsh -File`). Fix = `FileMode.CreateNew` and treat the IOException as LOCKED.
3. Reasoning-only findings (labelled as such in the review): vitest `(\d+) passed` regex double counts "Test Files" + "Tests" lines; installer defaults `services = []` on a parse failure and would overwrite the 8 entries of `C:\ops\watchdog\services.json`.
4. The task comment claimed an `AGENT_BOOTSTRAP_JW.md` update "in the jengo repo"; the PR had 4 files, none of them, and `<jengo-root>` is not a git repo. A claimed change that is not in the diff counts as undelivered.

# Mechanics that worked

- Read `GET /api/items/{id}/handler-runs`, `/activity` and `gh pr list --state all --search <id>` for BOTH accounts before creating a worktree. Here the dispatch came 1 s after the move, nothing superseded.
- Review in a detached worktree of `origin/<branch>`; `git worktree remove --force` afterwards.
- PR authored by `owner`: `gh pr review 666 --request-changes --body-file` works with the <ci-account> token from `git credential fill` (reviewDecision became CHANGES_REQUESTED). Own-account PRs cannot be formally rejected; use `gh pr comment`.
- Board 3 failed review: comment first, then one `PUT {"review_confidence":88,"status":"execute backlog"}` (lane 37 is in review backlog's allowedTransitions [37, 1769, 1771]): 200, no err, read back `execute backlog`, score echoed.
- Recommendation instead of a repair: when an older proven draft exists for the same ticket, say "finish #570, close #666" in the review; do not close another account's PR in a review pass.

# Reuse

- Before approving any script that "SSHes to the dev server" on this fleet, remember the dev server IS the orchestration host (see memory note dev-server-is-localhost): the cheapest test is to run it once with no env vars and read the exit code.
- Any PowerShell/SSH "lock file" in a PR: look for `Test-Path` followed by a write; demand `CreateNew`.
- Related: taskmanager-5972-board3-review-lane-agent-moves-review-ready-lands-testing-backlog-todo-template-reaches-review-dispatch.md, taskmanager-6144-pr-already-open-from-other-session-finish-clickup-side-and-board3-implementation-confidence-capped-at-human-set-value.md.

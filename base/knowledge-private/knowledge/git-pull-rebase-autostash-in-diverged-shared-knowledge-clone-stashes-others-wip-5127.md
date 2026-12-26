# `git pull --rebase --autostash` in the shared knowledge clone: do not (task 5127, 2026-10-17)

## What happened
A REVIEW session on task 5127 (gateway audio pipeline, PR #10 already merged, status bounced testing -> review by the
fire-retry mechanism of task 5524) wanted to "refresh" `<jengo-root>\jengo-knowledge-private` and ran
`git pull --rebase --autostash -q` there. The clone is NOT a normal tracking clone: `git status` says it has diverged
(646 local vs 1336 remote commits) and many sessions leave uncommitted edits in it at the same time.

Effects, within about three minutes:
- `--autostash` silently moved eight other sessions' uncommitted files out of the working tree (events/reviewer.jsonl,
  instincts.jsonl, two knowledge docs, consciousness-startup.log, two deleted reflection logs, reflection.log-20261009.md),
  so their next append/commit would have started from a file without their own lines.
- `git rebase --onto X X` kept running (a 646-commit replay with patch-id comparison); the repo showed "You are currently
  rebasing" and a concurrent session was running `git push origin main` at the same moment.
- Killing the two git PIDs and running `git rebase --abort` did NOT restore the stash: the rebase had not initialised
  (`.git/rebase-merge/head-name` missing, only `autostash` present), so abort warned and left the stash commit dangling.

## Recovery that worked (zero content loss)
1. Stop only your own git PIDs (`Get-CimInstance Win32_Process -Filter "Name='git.exe'"`, match the pull/rebase command line).
2. Read the SHA in `.git/rebase-merge/autostash`; `git show --stat <sha>` to see exactly whose files are in it.
3. `git stash apply <sha>` (working tree was clean for those paths, so the 3-way apply is trivial).
4. Confirm no rebase process is running, then `rm -rf .git/rebase-merge`; `git status` no longer says rebasing.
5. HEAD never moved (still the same SHA), so nothing was committed onto a detached head.

## Rule
In the shared knowledge/identity/system clones never run pull, rebase, stash or `--autostash`. Read what you need from the
shared clone as-is. For anything that must reach the remote, use a throwaway `git clone --depth 1` in `C:\temp`, add your
exact paths, commit, push (this is also what the earlier notes on the diverged clone say). Remote counters (e.g.
logs/session-counter.txt) differ from the shared clone's copy: take the scratch clone's value.

Related: the HEAD-moves-under-you note (feedback-shared-knowledge-clone-head-moves...), jengo-integration Phase 7.

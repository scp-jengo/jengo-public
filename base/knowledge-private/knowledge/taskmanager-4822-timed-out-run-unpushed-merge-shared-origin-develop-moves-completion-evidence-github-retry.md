# TaskManager 4822: resuming a timed-out run - three traps (2026-10-18)

Context: PR #437 (Projects phase 2) was finished; the previous TODO run (agent-d10c82) timed out after 30 min with
its develop merge committed locally in the task worktree but never pushed.

1. **Dead vs live worktree writer.** A commit 3 minutes old in the task worktree looked like a concurrent session.
   `GET http://localhost:8199/api/agents` showed the earlier agent as `Failed: Timed out after 30 minutes`, so the
   unpushed commits were adoptable. Use that list (state + spawnedAt/completedAt) before the multi-minute
   repeated-diff liveness dance. Adopt: merge the newest develop, push first, verify afterwards.
2. **`origin/develop` moves under you.** All worktrees share one `.git`; another session's `git fetch` moves
   `refs/remotes/origin/develop` for every worktree. Mid-session, `git diff origin/develop` suddenly showed a whole
   feature (task 5399) as "deleted" on the branch and a missing AGENT_PROGRESS entry. It was not a silent drop from
   an earlier conflict resolution: develop had simply advanced (`git rev-parse origin/develop` changed from 8a29111
   to 1d611f6). I had already "restored" the entry against the moved ref; reverted it (`git checkout --
   AGENT_PROGRESS.md`), merged the new develop, and re-ran `diff <(git diff origin/develop --numstat|sort)
   <(git diff origin/develop...HEAD --numstat|sort)`: identical two-dot and three-dot numstat = no silent drops.
   Always `git rev-parse --short origin/develop` before trusting a diff against it.
3. **`completion_evidence` gate can fail on the server's own GitHub reachability.** PUT status review returned
   `{"gate":"completion_evidence","missing":["evidence_unverifiable"],"reason":"... GitHub could not be reached.
   Retry shortly"}`. It is transient, not a work problem; a second PUT 8 s later landed. Comment first, then retry
   the PUT (bounded, 2-3 tries) - do not park in needs input for this.

Also: a baseline for "are these reds mine?" is cheap - take the red names from the trx/console log, run only those
classes (`--filter "FullyQualifiedName~A|FullyQualifiedName~B"`) on a detached worktree of plain origin/develop, and
diff the name sets (here 39 vs 40, PR set a strict subset). A junction (`mklink /J`) to the PR's `node_modules`
gives the baseline worktree vitest in seconds.

# Dev-server task-clone cleanup: prove "unpushed" clones are squash-merged (task 3830, 2026-09-20)

**Situation:** after the 2026-09-20 C: incident, ~184 old task checkouts (~54 GB) in `C:\projects` + `C:\jengo\projects`
were kept because `git` reports "unpushed commits". A squash-merge rewrites the sha, so `git log --not --remotes`
and even `git cherry` (patch-id per commit) never see the content as merged. Age alone is a bad criterion:
only 5 of the 114 provably-merged clones were older than 30 days.

**What proves equivalence (use in this order, all read-only):**
1. `git fetch --no-tags <ssh-url> '+refs/heads/*:refs/remotes/origin/*'` first - the base repos' `origin/*` refs were 10 days stale.
   Use the SSH alias for the owner (`github.com-<github-org>`, `-owner`, `-a client`); the embedded-token https origins are dead.
   TRAP: an alias origin looks like `user@example.com:owner/repo.git`, so a regex `github\.com[:/]` does NOT match it
   (silently "no-github-origin"): use `github\.com(?:-[\w-]+)?[:/]`.
2. `git merge-tree --write-tree base HEAD` == `base^{tree}` -> merging the branch adds nothing (git >= 2.38). Conflict = later edits, not proof.
3. GitHub API `GET repos/{o}/{r}/commits/{sha}/pulls` for HEAD: a MERGED PR whose `base.ref` is develop/main/master proves the tip
   was merged (moved 122 of 146 "unproven" checkouts to proven). Require `base.ref` to be a default branch (stacked PRs merge into feature branches).
   HTTP 422 "No commit found" = the sha was never pushed (often a purely local merge commit): then test each `rev-list --no-merges HEAD --not --remotes`
   commit separately, do not conclude "never pushed" from the tip alone.
4. Still gate on: clean tracked tree, zero untracked, HEAD unchanged at delete time, idle > 7 days (live sessions use worktrees).

**Tokens:** ambient `GH_TOKEN` here is the <ambient-account> account and 404s on <ci-account> repos; vault (<ci-account>) and [vault] (owner)
were enough for read-only PR lookups. Pass via env var to the script, never write to disk.

**Other things learned on the box:**
- `<jengo-root>` is a SYMLINK to `C:\jengo\projects` - a size survey of both roots double-counts 17 GB.
- `jengo-knowledge-private/.git` was 5.9 GB (5.6 GB loose objects, packs 165 MB, 80 orphan `.idx`): `git gc` candidate, likely leftovers of the 2026-09-11 history purge.
- `Jengo-Disk-Maintenance` (schtask, C:\ops\watchdog) had never run (LastTaskResult 267011); its clone rule deletes only clean + fully-pushed clones,
  so squash-merged clones stay forever. It also uses Remove-Item, leaving stale `.git/worktrees/*` entries (`git worktree prune`).
- Deploy worktrees `C:\deploy-worktrees\a client-platform-{prod,test}` are dirty only with auto-generated version stamps and are reset (`git reset --hard`, `git clean -fd`)
  by `deploy-test.py` / `deploy-production.py` on every run: leave alone.
- System-managed pagefile auto-grows (19.3 GB seen during incident vs 16 GB now); a fixed 12 GB min=max is the sensible cap (peak commit ~32.8 GB vs 24 GB RAM).
- `python -c`/heredoc with `'C:\'` in the Bash tool gets mangled: write helper scripts with the Write tool into C:\ops instead.
- jengo-knowledge-private: trunk is `main`; `master` is a stale legacy branch (I fast-forwarded it by mistake with `push <url> HEAD:master`, harmless but wrong). The shared clone often can't merge origin/main (other sessions' uncommitted log files block it): cherry-pick your commit in a throwaway `git worktree add --detach C:/temp/kp-<task> origin/main` and `git push <ssh-url> HEAD:main`, then remove the worktree.

**Artifacts:** `C:\ops\task3830-*.py` (analysis, pr-check, bucket, apply-delete with dry-run default), `task3830-clones-decision.csv`, `task3830-report.md`.

Related: [[branch-reconciliation-scan-false-positive-squash-merge-3172]], [[dev-server-ops-scripts-untracked-c-ops-disk-maintenance-refinement-3832]],
[[predecessor-pr-object-stays-open-content-already-merged-via-squash-397]].

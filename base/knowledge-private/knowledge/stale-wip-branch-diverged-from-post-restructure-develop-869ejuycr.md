# Abandoned WIP branch pre-dating a repo rename/restructure needs an explicit ancestry check, not just a merge attempt

## What happened
Completing an abandoned WIP in `whatsappbridge-869ejuycr` (task 869ejuycr) required merging
the branch forward before it could ship. `git status` showed the branch tracking
`origin/master` — but per [[whatsappbridge-trunk-branch-is-master]] /
[[whatsapp-bridge-vs-whatsappbridge-repo-name-trap]], the repo was renamed
`whatsappbridge`→`whatsapp-bridge` and restructured (`master`→`develop`+`main`) back on
2026-08-09, over two weeks before this WIP branch was created. `git ls-remote origin` on the
worktree's own (stale) origin URL failed outright ("Repository not found") — exactly the
known trap. Re-pointing at the real hyphenated URL and fetching worked, but `git branch -a`
had *already* shown a plausible-looking `origin/master` with real commit history before that
— those were stale locally-cached remote-tracking refs from a fetch that pre-dated the
rename, not a live read. Don't trust `git branch -a` alone as proof a remote is reachable;
it only reflects the last successful fetch, however old.

Once pointed at the real remote, `git merge-base <branch-tip> <real-develop>` returned a
commit (`ac845f8`) that sits **4 commits behind** the WIP branch's own tip — meaning the WIP
branch's most recent 4 commits (two merged PRs' worth of work, #52 "deploy smoke check" and
#53 "send-reply-async") are **not reachable from the current `develop`/`main` at all**. Either
that work was carried forward by a different mechanism during the restructure (unverified),
or it was genuinely dropped. This is a real, structural risk beyond "grab the abandoned WIP
and merge develop in" — the WIP branch itself may already be sitting on top of previously-
shipped-but-now-orphaned commits, not just missing new upstream work.

## How to apply
Before merging `develop`/`main` into any WIP branch found in a worktree that pre-dates a
known repo rename/restructure (check the relevant `*-repo-name-trap.md` /
`*-trunk-branch-is-*.md` knowledge doc for the repo first):
1. Point the worktree's `origin` at the *current* remote URL explicitly
   (`git remote set-url origin <real-url>`) — don't rely on stale cached refs.
2. Fetch the real trunk branch(es) into distinctly-named refs
   (`git fetch <url> "+refs/heads/develop:refs/remotes/realorigin/develop"`) so you can
   diff/merge-base against them without disturbing the worktree's existing (dead) `origin/*`
   tracking refs.
3. Run `git merge-base --is-ancestor <old-base-commit> <real-trunk>` (or plain `git
   merge-base`) to check whether the WIP's own recent history is actually reachable from the
   current trunk, not just "does merging succeed." A clean, conflict-free merge can still
   silently carry commits that already diverged from what the current trunk considers
   canonical — the merge-base position, not the merge exit code, is what tells you this.
4. If commits behind the merge-base look like previously-shipped, PR-referenced work (commit
   messages mentioning `#N`/task IDs), flag it explicitly rather than silently re-shipping or
   silently dropping it — a human may need to confirm whether that work is still needed or
   was intentionally superseded during the restructure.

## Outcome
Flagged the 4-commit gap in this session's `AGENT_PROGRESS.md`/PR body context rather than
either re-doing that work or assuming it was already covered. The merge itself only produced
one real content conflict (`AGENTS.md`'s repo-name/branch-model section — resolved by taking
the current, correct side) — everything else auto-merged cleanly, which is exactly the kind
of "looks fully resolved" signal that would have masked the deeper ancestry gap if the
merge-base check hadn't been run explicitly.

See also: [[whatsappbridge-trunk-branch-is-master]],
[[whatsapp-bridge-vs-whatsappbridge-repo-name-trap]],
[[whatsappbridge-github-auth-fully-expired]] (same repo, same GH-auth-flip pattern reconfirmed
this session — `gh auth token --user <owner-account>` worked despite `gh auth status` reporting
the token invalid, matching the documented flip-flop; used directly via `git push`/curl rather
than fighting `gh auth switch`'s own stale cached account state).

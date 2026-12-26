# Incident: `cd X && a; b; c` ran `git reset --hard` and `sparse-checkout set` in the SHARED knowledge clone (task 6105, 2026-10-20)

Recovered in about five minutes; no committed work lost. Written down because the two traps stack and both look harmless.

## What happened

One Bash call, simplified:

```
export MSYS_NO_PATHCONV=1
git clone --filter=blob:none --no-checkout --quiet "$REMOTE" /c/tmp/kp6105 | tail -3
cd /c/tmp/kp6105 && git sparse-checkout init --cone
git sparse-checkout set knowledge logs events insights
git checkout main
git reset --hard origin/main
```

1. `MSYS_NO_PATHCONV=1` stops Git Bash translating `/c/tmp/kp6105` for the NATIVE `git.exe`, which reads it as
   root-relative on the current drive: the clone landed in `C:\c\tmp\kp6105`. Bash's own `cd /c/tmp/kp6105` (an MSYS
   path, so it worked as written) then failed. `| tail -3` hid the clone's real destination.
2. `&&` guards only the command right after it. Everything after the first `;` ran in the previous working
   directory, which was the shared clone `<jengo-root>\jengo-knowledge-private`.

Effect there: `sparse-checkout set` switched on cone sparse checkout (every other directory dropped from the working
tree), and `reset --hard origin/main` moved HEAD off the clone's real tip `1a32c5ed4` (646 commits ahead of origin,
which is by design: sessions publish through scratch clones) and rewrote every tracked file, wiping uncommitted edits.

## Recovery that worked

1. `git reflog` showed the old tip as `HEAD@{1}`; `git status --short | grep -v '^??'` confirmed nobody had written
   tracked files since (otherwise save a `git diff` patch first).
2. `git sparse-checkout disable`, then `git reset --keep 1a32c5ed4`. `--keep` refuses instead of clobbering local edits,
   so it is the safe form of "put HEAD back".
3. Verify against the pre-incident numbers: ahead/behind 646/1981, all top-level directories present, untracked count
   unchanged (71).

Not recoverable: the uncommitted edits to tracked files (`events/clickhub-coder.jsonl`, `instincts/instincts.jsonl`,
`logs/consciousness-startup.log`, two knowledge docs). `origin/main` holds longer versions of four of the five, so they
were most likely duplicated by scratch-clone pushes, but that cannot be proven. No shadow copies (`vssadmin list shadows`).

## Prevention

- Never put a `cd` before a `;`. Use `cd X || exit 1`, or chain the whole destructive sequence with `&&`.
- Assert the location before `reset --hard`, `checkout`, `clean` or `sparse-checkout set`:
  `[ "$(git rev-parse --show-toplevel)" = "C:/expected/path" ]`.
- Do not `export MSYS_NO_PATHCONV=1` for a command that passes `/c/...` paths. Give native tools Windows paths with
  forward slashes (`C:/tmp/x`) and scope the variable to the one command that needs it (`MSYS_NO_PATHCONV=1 git show ref:path`).
- Create the scratch directory in one call and confirm it (`git -C <path> rev-parse --show-toplevel`) before any
  destructive step in the next.
- Related: [[feedback-knowledge-clone-diverged-645-commits-push-via-scratch-clone-never-branch-push]] says never reset
  the shared clone; this is how it nearly happens by accident.

## Second occurrence (task 5835, 2026-10-22) - same chain, milder blast radius

Call shape: `export MSYS_NO_PATHCONV=1; ORIGIN=$(git -C /c/projects/jengo/jengo-knowledge-private remote get-url origin) && ... && git clone ...; cd /c/jengo/projects/kn-5835-scratch && git rev-parse ...; git sparse-checkout init --no-cone; git sparse-checkout set <5 paths>; git checkout -q main`.
With the variable exported, native `git -C /c/...` failed (root-relative path), the `&&` chain died after the assignment, the clone never happened, `cd` failed, and the `;` steps ran in the previous cwd - the `knowledge/` subdir of the shared clone.

- Damage: sparse-checkout switched on with patterns prefixed `knowledge/` (the cwd), 3032 tracked files removed from the shared working tree (flagged skip-worktree); `git checkout -q main` was main -> main, so HEAD and all commits were untouched; no tracked edit was lost (`ls-files -d` 0, status identical before/after).
- Recovery (about two minutes): record `git status --short` and `ls-files -v | grep -c '^S'`, then `git -C <shared> sparse-checkout disable`, then rewrite `.git/info/sparse-checkout` to `/*`. Verify HEAD unchanged, skip-worktree 0, status byte-identical, log files present.
- What would have prevented it: the Prevention list above, exactly. The memory index entry for this incident was in context and I still exported `MSYS_NO_PATHCONV=1` for the whole call. Make the safe shape the habit: one call to create and verify the scratch clone (`git -C C:/jengo/projects/<dir> rev-parse --show-toplevel`), a separate call for any sparse/checkout/reset, and `cd X || exit 1`, never `cd X; ...`.
- Also: a plain full `git clone --filter=blob:none <origin> C:/jengo/projects/<dir>` (no `--no-checkout`, no sparse) is enough for the end-of-session log appends and removes the empty-index and sparse traps; it checked out 8690 files in under a minute.

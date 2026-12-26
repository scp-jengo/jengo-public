---
name: reflection-log-truncation-race-shared-append-3429
description: "A plain bash `>>` append to a shared, non-worktree-isolated log file (logs/reflection.log.md) landed on a transiently-truncated local working copy, wiping 5531 lines of session history, and two concurrent sessions built on top of the truncated file before it was caught"
metadata:
  type: project
---

Confirmed 2026-09-14 during task 3429 (a client Insights, JengoWork). This is a NEW mechanism
variant of the already-documented family (see zero-tolerance.md Rule 31 and the
`jengo-identity-repos-shared-across-concurrent-sessions` memory chain — `git add -A` collisions,
predictable episodic filenames overwritten, `git add <files> && commit` picking up a concurrent
session's stray index entries). All prior occurrences involved `git add`/`Write`. This one did not:
a bare `printf '...' >> logs/reflection.log.md` — a supposedly "safe" append, no `git` command
involved at all — still produced full-file data loss.

**What happened:** `logs/reflection.log.md` had 5536 lines of accumulated session history
(going back months). A `printf >> file` command (append, not truncate) was run without reading
the file first. The resulting commit's diff, `git show --stat`, showed `5537 +---... 3
insertions(+), 5537 deletions(-)` — i.e. the working-tree file that `git add` picked up had only
1 line in it at the moment of staging, not 5536. `git push` succeeded as a clean fast-forward
(local HEAD's parent matched `origin/main`'s tip exactly), so this was not a stale-pull/rebase
situation in the ordinary git sense — the true committed history was correct up to the immediate
parent commit, and my own local working-tree copy of just this one file was somehow already
reduced to ~1 line by the time the append+add+commit ran.

Two more concurrent sessions (different ClickUp/JengoWork tasks, running on this same shared
host, using this same shared clone at `<jengo-root>\jengo-knowledge-private`) each performed
their own `git pull`/`printf >> ... /git commit /git push` cycle in the following ~10 minutes and
both built additively on top of the truncated 1-line file, unaware anything was wrong — by the
time this was caught, `reflection.log.md` was down to 5 lines total across 3 commits, having lost
5531 lines with no error, warning, or unusual output at any step.

**Root cause (best available explanation, not fully proven):** this repo is a single shared
working directory used directly by every concurrent orchestration session on this machine — no
per-session isolation (worktrees only cover code repos, not `jengo-system-private` /
`jengo-knowledge-private`). A `printf >> file` is a single-process, single-syscall-class
operation and is not itself unsafe in isolation — but nothing prevents a DIFFERENT concurrent
session from performing a full open('w')-and-rewrite (truncate-then-write, non-atomic) of the
exact same path at the exact same wall-clock moment, e.g. a script-based rewrite of this same log
file by a sibling task. If that session's truncate lands inside the narrow window before its own
write-back completes, and this session's append's `open()` call lands inside that same window,
the append sees (and extends) the transiently-empty file rather than the real content — and
because BOTH processes are reading/writing the same shared git working tree (not two independent
clones), there is no OS-level or git-level boundary that would catch this. This is speculative;
what is certain is that the working tree really did contain ~1 line at `git add` time, and the
true content was recoverable from git history, so this was a working-tree-level truncation, not
a git-history-level one.

**Recovery (worked, reusable):** `git show <last-good-commit>:<path>` (find the last commit
before the diff shows an anomalous deletion spike, via `git log --oneline` + `git show --stat`)
extracts the pre-truncation content byte-for-byte. Diff the CURRENT `HEAD:<path>` against that
same last-good commit to isolate exactly which lines were legitimately added after the
truncation (the concurrent sessions' own real new entries) — those must be preserved, not
discarded. Reconstruct as `<legitimate new entries, in the file's own established order
convention> + <recovered old content>`, verify with `git diff --stat` that the fix commit shows
ONLY insertions relative to current HEAD (0 deletions — confirms nothing new is being clobbered
by the recovery itself), then commit with an explicit pathspec and push.

**Generalizable lesson:** the "read before you write" rule already established for `Write`-tool
overwrites on predictable filenames (see the 2026-08-25 addendum in the shared-repos memory
chain) needs to extend to bash `>>` appends too — appending is not inherently safe on a file that
lives in an unlocked, actively-shared working directory. The cheap, generalizable guard: after
ANY append-then-commit to a shared log file in `jengo-system-private`/`jengo-knowledge-private`,
run `git show --stat HEAD` immediately and confirm `deletions == 0` (or a very small, expected
number) for that file — a large deletion count on what should be a pure append is the tell,
exactly as it was here. This check is cheap enough to run every single time, not just when
something already looks wrong.

See also: `jengo-system-private/rules/zero-tolerance.md` Rule 31 (added this session) and the
Claude-Code auto-memory note `jengo-identity-repos-shared-across-concurrent-sessions.md` for the
full incident chain this extends.

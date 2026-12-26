---
title: Heredoc append (`cat >> file << 'EOF'`) truncated a 20,748-line shared file to 5 lines
source: task 869eg0zye session, 2026-08-10, jengo-knowledge-private/logs/reflection.log.md
type: discovery
date_integrated: 2026-08-10
tags: [bash, git, data-loss, shared-repo, near-miss, reflection-log, tooling-gotcha]
relevance_to_jengo: Every orchestration session's mandatory Step A ends with an append to
  this exact shared, ever-growing log file. A silent truncation here is a standing risk
  for every future session, not a one-off.
---

# Heredoc append truncated a large shared log file

## Core Claims

1. Running `cat >> "<path>/reflection.log.md" << 'EOF' ... EOF` against a 20,748-line
   shared log file did not append — the file on disk ended up as 5 lines total (the
   heredoc's own ~2 lines plus one pre-existing entry that happened to survive at the
   tail).
2. This was committed and pushed to the shared `jengo-knowledge-private` repo before
   being noticed. The only signal was an abnormal `git commit` summary line
   (`1 file changed, 1 insertion(+), 20747 deletions(-)`) — nothing else in the normal
   flow (no error, no warning beyond the usual LF/CRLF autocrlf notice) flagged the
   problem.
3. The prior full content was NOT lost — it was recoverable from the previous commit
   (`git show <prev-sha>:logs/reflection.log.md`), because this repo commits (and had
   just committed) before the truncating write happened. Recovery was a straight
   `git show <prev-commit>:<path> > tmpfile; cp tmpfile <path>` restore, then a safe
   re-append.
4. The safe re-append that worked: `printf '\n<entry>\n' >> file`, with an explicit
   `wc -l` line count captured immediately before and immediately after, asserting the
   delta equals exactly the number of lines added. This makes any future truncation
   visible immediately, before `git add`/`git commit`, rather than after push.

## Key Concepts

- **Silent truncation vs. append**: `>>` is POSIXly defined as append-only and should
  never truncate. The exact root cause in this session's specific shell/tool
  environment was not conclusively isolated (candidates: the file's size, a
  Windows/Git-Bash line-ending interaction, some interaction with the heredoc
  delimiter parsing) — but the *practical* lesson does not depend on isolating the
  root cause: treat any bulk redirect onto a multi-thousand-line file as unverified
  until the line count is checked.
- **The commit-message delta as an involuntary safety net**: `git commit`'s own
  "N insertions(+), M deletions(-)" summary line is a free, already-available
  truncation detector — an append that should only ADD lines but shows a large
  deletion count is a hard stop-and-investigate signal, not something to skim past.

## Architecture / Mechanism

This repo's `logs/reflection.log.md` is the cumulative, append-only reflection log
written by the mandatory Step A of nearly every orchestration session (see
`jengo-system-private/skills/jengo-integration.md`). By 2026-08-10 it had grown to
20,748 lines across many months of sessions. Every session's Step A instructs either
a one-line "no new patterns" append or a fuller entry — both go through some kind of
shell redirect or Edit-tool append onto this same growing file. As the file grows,
naive heredoc-based appends become a higher-stakes operation: the blast radius of a
truncation bug is the ENTIRE shared log, not just the current session's own line.

## Implications for Jengo

- **Never trust a bare heredoc append on a large (thousands-of-lines) shared file.**
  Before committing, always capture `wc -l` on the target file immediately before AND
  immediately after the write, and assert the after-count equals before-count plus the
  number of lines just added. If the delta is negative or wildly off, STOP — do not
  `git add`/`commit`/`push` — investigate first.
- Prefer the Read+Edit tool pair (targeted string replacement anchored on the file's
  actual current tail, read via `Read` with an `offset` near the end for a huge file)
  over a shell heredoc redirect for appending to any file already known to be large.
  This session's actual recovery used exactly this: `Read` with `offset` near
  end-of-file to get exact tail content, then `Edit` with `old_string` anchored on
  that real tail — which is inherently truncation-safe because `Edit` fails loudly
  on a non-matching `old_string` rather than silently overwriting.
- For a POSIX `printf '...' >> file` as a shell-side alternative, the same
  before/after `wc -l` check applies — `printf`'s own append behavior was fine in
  this session; the point isn't "printf is safe and heredoc is unsafe" in any
  provable general sense, it's "verify the delta regardless of which mechanism is
  used, every time, on every large shared file."
- If a truncation is discovered AFTER push: don't panic-force-push or attempt a
  history rewrite on a shared repo. A plain `git show <last-known-good-sha>:<path>`
  restore + a new corrective commit is sufficient, fast, and leaves an honest trail
  (see this doc's own recovery commit `a6c0d025` in jengo-knowledge-private) — safer
  than any rebase/force-push on a repo other sessions may be concurrently reading.

## Connections to Existing Knowledge

- Distinct from, but same *class* of risk as, [[jengo-identity-repos-shared-across-concurrent-sessions]]
  and the Step B/C `git add -A` staging-scope warnings baked into this session's own
  system prompt (both are "shared, non-worktree-isolated repo, one session's mistake
  affects everyone" risks) — this one is specifically a *content-loss* risk rather
  than a *scope-bleed* risk, but the mitigating discipline (verify before you commit,
  in a shared repo, every time) is the same underlying principle.

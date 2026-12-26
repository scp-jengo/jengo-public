# `git commit` with no pathspec sweeps a concurrent session's pre-staged files, even without `git add -A`

The standing rule for jengo-identity-private/jengo-system-private/jengo-world-private/
jengo-registry-machine/jengo-knowledge-private (all shared clones, not worktree-isolated) is
"never `git add -A`, stage exact paths". That rule is necessary but not sufficient.

Confirmed on task 728 (2026-08-26): ran `git add insights/insights.jsonl knowledge/<my-new-doc>
logs/reflection.log.md logs/session-counter.txt` — four exact paths, no `-A`. `git status --short`
immediately after showed those 4 as staged, correctly. But `git commit -m "..."` (no pathspec on
the commit itself) also included two OTHER files — `knowledge/review-merge-via-git-ssh-when-
github-api-dead-739.md` and `knowledge/seo-god-github-cli-all-accounts-revoked-746.md` — that a
concurrent session (task 747) had already `git add`-ed to the SAME shared index before this
session's own `git add` ran. `git commit` with no pathspec always commits the entire current
index, regardless of which `git add` call put each file there.

The swept-in content was legitimate (a real correction from task 747's review session) and
nothing was lost or corrupted — but it landed under this session's commit message/authorship
instead of task 747's, and could just as easily have been a half-finished edit if the other
session's `git add` had fired mid-write.

**How to apply:** on these shared-clone repos, prefer `git commit -- <exact paths>` (pathspec on
the commit itself, not just the preceding `add`) so the commit is scoped even if another
session's unrelated files are sitting staged in the same index at commit time. If a mixed commit
already landed and pushed: check whether the swept-in diff is coherent/complete (not a
half-written file) before deciding whether to leave it — rewriting shared `main` history to
un-mix it is a bigger risk than a commit-message misattribution on otherwise-correct content.

**Second confirmed occurrence, task 874 (2026-08-28):** same shape, `jengo-knowledge-private`
again — `git add <3 exact paths>` then plain `git commit -m "..."` swept in a concurrent
session's own real, coherent work (task 867's addenda to two other knowledge docs, plus a
`session-counter.txt` bump) into this session's commit. Content was legitimate and complete, same
"leave it, don't rewrite history" verdict as task 728. Two occurrences 2 days apart on the same
repo confirms this needs the `git commit -- <paths>` habit applied by default here, not treated as
a rare edge case.

**Third confirmed occurrence, task 3067 (2026-09-12):** `git add logs/reflection.log.md
events/session.jsonl` then plain `git commit -m "..."` also committed `logs/session-counter.txt`
that a concurrent session had already staged mid-increment ("4066" -> "4065" in this commit,
even though the working-tree file already read "4066" again from that other session's subsequent
uncommitted edit). Unlike the prior two occurrences, the swept-in value was actively *wrong*
(a decrement, not the intended increment) at the moment of commit — cosmetic and harmless for the
counter's only use (a `% 10 == 0` periodic-check trigger), but confirms the swept-in content isn't
always a clean, complete unit of work the way tasks 728/874 were. Left as-is per the same
don't-rewrite-shared-history verdict.

---
title: git stash is repo-wide, not per-worktree — cross-session collision and recovery
source: task 869ec3a53 (a client-platform), 2026-08-01
type: discovery
date_integrated: 2026-08-01
tags: [git, worktree, concurrency, orchestration, recovery]
relevance_to_jengo: Jengo runs many concurrent orchestration sessions against the same base repos via `git worktree add`. Each worktree gets its own working directory and branch, but `git stash` operates on a single ref (`refs/stash`) shared by the ENTIRE repository — every worktree of that repo, no matter which branch or task. This is not documented anywhere in the existing worktree/zero-tolerance protocols and caused a real cross-task collision this session.
---

# git stash is repo-wide, not per-worktree

## Core Claims

1. `git worktree add` isolates working directory, index, and HEAD per worktree — but does **not** isolate `git stash`. All worktrees of one repository share one `refs/stash` ref and one reflog stack.
2. `git stash push` (or `git stash`) always appends to the SAME shared stack, regardless of which worktree ran it.
3. `git stash pop` / `git stash apply` with no explicit `stash@{n}` argument always operates on `stash@{0}` — the most recently pushed entry on the SHARED stack, not "the one I just pushed from this worktree."
4. If two concurrent sessions (different worktrees, different branches, different ClickUp tasks) both run bare `git stash` / `git stash pop` within the same few-second window, the second session's pop can silently apply the FIRST session's stashed changes into the SECOND session's working directory — and vice versa. Neither command errors; both look like they succeeded.
5. `git stash push` creates a real (multi-parent) commit object before adding it to the stash ref list. Even if a stash entry is removed from `refs/stash`'s reflog (by someone else's `pop`/`drop`, or an index shift), the commit object itself survives as a dangling/unreachable commit until git gc — recoverable via `git fsck --unreachable --no-reflog | grep commit`, then matched by parent SHA / diff content, then restored with `git stash apply <sha>`.

## Key Concepts

- **Stash entry structure:** a stash push (with `-u`) creates up to 3 commits: the top-level "WIP on \<branch\>: ..." commit (parents: HEAD-at-stash-time, an "index on ..." commit for staged/tracked changes, and an "untracked files on ..." commit if `-u` was used).
- **Index race:** pushing to the stash stack is not atomic across processes in the sense that matters here — if session A pushes, then session B pushes before A pops, A's entry silently shifts from `stash@{0}` to `stash@{1}`, and B's new entry becomes `stash@{0}`. A bare `pop` from A now grabs B's entry.

## Architecture / Mechanism

Confirmed sequence this session (a client-platform, base repo shared by dozens of active worktrees):
1. Session 869ec3a53 (this session) ran `git stash -u` in worktree `a client-platform-869ec3a53` to snapshot its own WIP for a "does this test fail on a clean checkout" comparison.
2. Within the ~20s test-run window, a concurrent session (869eckp84, worktree `a client-platform-869eckp84`, branch `fix/869eckp84-sidebar-role-menu`) also ran a bare `git stash` in ITS worktree.
3. This session's subsequent bare `git stash pop` grabbed the NEW top of the shared stack — 869eckp84's sidebar/role changes — and applied them into THIS worktree's working directory. `git status` afterward showed completely unrelated files (`App.jsx`, `utils/roles.js`, `ChangesController.cs`) modified.
4. Recovery: immediately re-stashed the foreign content with a clearly labelled message (`git stash push -u -m "RESCUED foreign changes ..."`) so it stays intact and discoverable on the shared stack. Then searched `git fsck --unreachable --no-reflog | grep commit` for a commit whose message matched this session's own branch/bootstrap-commit ("WIP on feature/869ec3a53...") and whose `git diff <parent> <candidate> --stat` matched the known set of files this session had actually edited. Applied it back with `git stash apply <sha>`, verified the diff content matched exactly, then committed and pushed immediately (no further `git stash` calls for the rest of the session).

## Implications for Jengo

- **Never rely on `git stash pop`/`git stash apply` with an implicit `stash@{0}` in a repo that has multiple active worktrees from concurrent orchestration sessions** — which describes essentially every actively-worked project repo in this system (a client-platform alone had 50+ worktree entries at the time of this incident). The implicit top-of-stack can belong to a different session.
- If a stash operation must be used at all in a shared-worktree repo, prefer NOT using stash for anything beyond a few seconds of wall-clock time, and re-verify `git status`/diff content immediately after any pop — never trust that a pop "must have" restored your own changes just because the command exited 0.
- Prefer alternatives to stash entirely when possible: a throwaway WIP commit (`git commit -m "wip"` then `git reset --soft HEAD~1` when done) stays fully worktree-local and immune to this collision, since commits (unlike the stash ref) are only shared if pushed.
- If a collision is discovered (foreign files appear after a pop): (1) immediately re-stash the foreign content with a clear rescue message — do not discard it, you cannot know if it's the only copy; (2) search `git fsck --unreachable --no-reflog` for your own lost entry by matching commit message (mentions your own branch name / bootstrap commit subject) and `git diff <parent> <candidate> --stat` against the files you know you edited; (3) `git stash apply <sha>` (not `pop`, so the dangling commit isn't dropped until you've confirmed the content is right); (4) commit and push immediately — do not risk a second stash operation.
- This is a systemic gap in the current worktree protocol (`{REGISTRY_MACHINE}/worktrees.pool.md`, `jengo-system-private/CLAUDE.md`), which documents worktree isolation for working directories but says nothing about `git stash` not being covered by that isolation. Worth a protocol note.

## Connections to Existing Knowledge

- Related to `knowledge/git-reset-hard-in-worktree-destroys-own-uncommitted-edits.md` (task 869e9apmg) — same underlying theme: destructive/stateful git operations inside a worktree can destroy uncommitted work, but that case was self-inflicted (single session, single worktree) whereas this one is a genuine cross-session collision via shared repo state that isn't obvious from the worktree model.
- Related to the shared-tier-repo concurrent-write cautions in `jengo-system-private/skills/jengo-integration.md` (Phase 7) — that section already warns about `git add -A` absorbing a sibling session's uncommitted file in SHARED single-clone meta-repos (jengo-knowledge-private etc.). This finding extends the same class of risk to ORDINARY per-task worktrees of PROJECT repos, which were previously assumed fully isolated from sibling sessions.

## Actionable Takeaways

- Avoid `git stash` in any repo with active concurrent worktrees; use a throwaway commit instead when a "revert temporarily, test, restore" pattern is needed.
- If `git stash` is unavoidable, always pass an explicit stash reference to `pop`/`apply` derived from a `git stash list` lookup keyed to your own branch name, immediately after your own push — never rely on implicit `stash@{0}`.
- After any stash pop, verify `git status`/diff content against files you actually expect to have changed BEFORE trusting the result — a clean exit code is not proof of correctness here.
- Know the recovery path (`git fsck --unreachable --no-reflog`) cold — it turned a potential full data-loss incident into a 10-minute recovery with zero lost work on either side.

## Addendum (2026-08-03, task 869ecwc0e, seo-god) — patch-file-first pattern avoids the collision entirely

The recovery above assumes stash was already used and a collision already happened. There's a
cheaper preventive pattern for the specific case this whole problem stems from: an agent accidentally
edited a file directly in the shared base repo (Zero-Tolerance Rule 5 violation) and needs to move
that edit into a proper per-task worktree without touching `git stash pop`/`apply` at all:

```bash
cd <base-repo>                                  # the accidental edit is here
git diff <file> > /some/task-scoped/path.patch  # independent copy OUTSIDE the stash mechanism
git stash push -m "<task-id> move to worktree" -- <file>   # empties the base repo's working tree
git worktree add ../<repo>-<task-id> -b <branch> origin/<default-branch>
cd ../<repo>-<task-id>
git apply /some/task-scoped/path.patch          # apply the independent copy, NOT via stash pop/apply
cd <base-repo>
git stash list                                  # confirm stash@{0} is still YOUR entry by message,
                                                 # immediately before dropping — this is the one place
                                                 # a collision could still show up
git stash drop                                  # safe: you never blind-`pop`, the patch file is the
                                                 # real source of truth and already applied elsewhere
```

Why this sidesteps the collision entirely: the patch FILE, not the stash entry, is what actually gets
applied to the new worktree (`git apply <path>`, never `git stash pop/apply`). The stash push/drop
pair is only used to clear the base repo's working tree back to clean — and `git stash list` right
before the `drop` gives one last explicit check (by commit message, not blind `stash@{0}`) that
nothing foreign landed on top in the interim. Confirmed clean on task 869ecwc0e: `git stash list`
immediately before `drop` showed exactly `stash@{0}: On develop: 869ecwc0e sync button worktree move`
— the entry pushed seconds earlier, no sibling-session collision — before dropping it.

This does not eliminate 100% of the risk (a sibling session could theoretically push between your
`stash push` and your `stash list` check), but it reduces the risk window to seconds instead of the
original incident's ~20s test-run window, and — critically — even in the worst case a collision only
affects the disposable `stash drop` step, not the actual recovered content (which already lives safely
in the worktree via `git apply`, independent of the stash ref).

## Addendum (2026-08-28, task 869eqp1vu, a client-platform) — THIRD occurrence, on the SAME stash
entry, from a NEW trigger: an empty `git stash` immediately followed by `git stash pop`

Confirmed a third collision on this exact repo's shared stash stack, and specifically on the exact
same rescued entry the original 2026-08-01 incident (task 869ec3a53, rescued by session 869eckp84)
had already restored and clearly labeled "RESCUED foreign changes ... accidentally popped by
concurrent session 869eckp84, restoring to stash immediately" — meaning this one shared entry has
now been blind-popped by 3 separate sessions across 4 weeks, and the underlying habit (reach for
`git stash` as a scratch buffer) has not been unlearned despite two prior documented incidents.

**New trigger, not covered by the "WIP snapshot" or "accidental base-repo edit" cases above:** a
REVIEW session wanted to temporarily revert a PR's fix (to confirm a "fails without the fix, passes
with it" regression-test claim) and reached for the classic `git stash` / `<edit file>` / test /
`git stash pop` bracket to restore afterward. `git stash` reported "No local changes to save" (the
worktree was clean at that point — the revert hadn't been made yet), so **nothing was pushed to the
stack**. The subsequent `git stash pop` still unconditionally popped `stash@{0}` off the SHARED
stack — a completely unrelated foreign entry — and applied it into this worktree, producing 2 real
merge conflicts (`UU` files) plus a third file modified clean. The empty first `git stash` gave a
false sense that the bracket was self-contained ("I pushed nothing, so popping is a no-op") — it is
not: `pop` does not check whether you personally pushed anything, it just pops whatever is on top.

**Silver lining — the safe-recovery path when the pop CONFLICTS (as opposed to applying cleanly and
silently polluting your tree):** `git stash pop` only DROPS the stash entry from the stack on a
*clean* apply. On conflict, the entry is left in place (confirmed via `git stash list` immediately
after: `stash@{0}` was still the same rescued entry, completely intact). This means the recovery is
trivial and zero-risk in the conflict case — `git status` to see the `UU`/`M` pollution, then a
single `git reset --hard HEAD` (no `MERGE_HEAD` is set by a stash-pop conflict, unlike a real merge,
so this fully and cleanly discards the popped content from the working tree and index without
needing `git merge --abort`), then `git stash list` again to confirm the foreign entry is still
present and untouched. Total recovery time here: under a minute, zero content loss on either side.
The DANGEROUS case remains a *clean* pop — it silently succeeds, drops the foreign entry from the
stack (now unrecoverable via `stash list`, only via `git fsck --unreachable --no-reflog` per the
original incident above), and pollutes your working tree with files you never touched, which you
might not notice before committing.

**Actionable refinement:** the existing "avoid stash in shared-worktree repos" guidance below is
necessary but not sufficient — it doesn't cover the specific "temporarily revert X, test, restore X"
bracket pattern a review session commonly reaches for. For that exact pattern, prefer a **direct
file edit with an explicit backup**, never `git stash`, regardless of whether you believe you have
zero local changes to protect:
```bash
sed -i.bak 's/<the guard line>/\/\/ TEMP-DISABLED: <the guard line>/' <file>   # or a manual Edit
<run the test — confirm it now fails/reproduces the bug>
mv <file>.bak <file>                                                          # or Edit back verbatim
git diff --stat HEAD                                                         # confirm zero net diff
```
This has zero interaction with the shared stash ref, is trivially auditable (`git diff HEAD` before
and after must show nothing), and cannot be affected by any concurrent session's stash activity no
matter how many other worktrees of the same repo are active. Used successfully in this same review
session immediately after the stash near-miss, to independently confirm PR #1213's own
red-before/green-after regression-test claim.

## Update 2026-10-18 (task 5838, taskmanager): the collision can be your OWN chained pop, after the Bash tool backgrounds the call
- Variant not covered above: one Bash call held `git stash push src/App.css -q && npx vitest run ... ; git stash pop -q` (to prove a new test fails on the old CSS). vitest cold start under a loaded, nearly full disk took longer than the tool timeout, so the call was moved to the background mid-chain. With my edit sitting in the stash and no output yet, I ran a manual `git stash pop` to get it back. The still-running chain then reached its own `git stash pop -q` and popped the NEXT entry on the shared stack, another session's `feature/3532-i18n-nl-en` stash, into my worktree: 8 files UU (en.ts, nl.ts, ...), and `vitest` died on `<<<<<<< Updated upstream` markers in en.ts.
- Why it was recoverable: a pop that conflicts does not drop the entry, so the other session's stash stayed on the stack intact. Fix was `git reset -q -- <the 8 UU files>` + `git checkout -- <the 8 files>` (only the files I never touched), then re-check `git status` shows exactly my own edits and `git stash list` still has their entry. Never `git stash drop` it.
- Rules that follow: (1) in a project repo with worktrees never use stash for a "does it fail on the old code" check; copy the file out and diff, or re-apply the old rule's regexes in a scratch script (`node guard_check.mjs <old css>` took 1 s and proved 2 of 5 checks go red); (2) a stash push and its pop must never live in one command chain that can outlive the tool timeout; (3) after a call is moved to the background, assume the rest of its chain WILL still run before you "repair" what you think was interrupted.

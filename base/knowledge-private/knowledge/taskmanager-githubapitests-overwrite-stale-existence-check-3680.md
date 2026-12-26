---
title: A file-existence check done before discovering a merged sibling PR is a stale assumption that survives into a later Write call
source: JengoWork task 3680 (board 3, "Scope TaskManager's GitHub branch/PR panel per board via RepoWatch")
type: pattern
date_integrated: 2026-09-19
tags: [taskmanager, jengowork, worktree, git, stale-read, write-tool, test-files]
relevance_to_jengo: Generalizes the existing base-repo-staleness knowledge (taskmanager-base-repo-checkout-on-main-gives-stale-file-reads-3655) from "don't trust a Read against a stale checkout" to "an existence-check's negative result doesn't get automatically invalidated just because you later learn the branch moved" — a narrower, easier-to-miss failure mode that hits Write specifically.
---

# TaskManager: a "file doesn't exist yet" check can go stale mid-session and survive into a destructive Write

## Core Claims

1. **A `find`/`ls` check for whether a file exists is a snapshot, not a standing fact** — if
   it was run against a stale checkout (here: the base repo on `main` instead of `develop`,
   per `taskmanager-base-repo-checkout-on-main-gives-stale-file-reads-3655`) and the session
   later discovers the branch has moved (a sibling PR merged since the task was refined), the
   earlier "doesn't exist" result is not automatically re-validated. On task 3680, `find
   TaskManager.Api.Tests -iname "GitHubApiTests.cs"` returned nothing against the base repo
   (on `main`), and separately `gh pr list --search 1732` showed PR #121 (ahead/behind + CI
   status) had merged — a merge the task's own technical notes had explicitly assumed was
   still unmerged (stale-at-refinement-time information). Both facts were individually
   correct at the moment each check ran. What never happened was re-running the existence
   check specifically for `GitHubApiTests.cs` against the now-confirmed-current `develop`
   state before calling `Write` on that exact path — the file had shipped as part of PR #121
   and was silently overwritten.
2. **The task's own "How to test" section naming an exact file
   ("modeled on RepoWatchApiTests.cs / GitHubApiTests.cs") should be read as two hypotheses,
   not one fact and one instruction** — "RepoWatchApiTests.cs already exists, model your new
   test on its patterns" turned out true; "GitHubApiTests.cs" was ambiguous between "a
   sibling file to model on" and "the exact file you're about to create," and it was actually
   the former (it already existed, from a different, subsequently-merged task). Any filename
   cited in a task's testing instructions deserves its own existence check against the
   worktree's real base commit, immediately before the `Write` call that targets it — not
   inherited from an earlier check against a different branch state.
3. **Recovery is cheap once caught**: `git show origin/<base-branch>:<path>` recovers the
   pre-overwrite content even after `Write` has already run locally (as long as nothing has
   been committed/pushed yet, or even after — the blob is still reachable from the base
   branch's history). The fix here was not "start over" but "diff the two versions, keep both
   sets of tests, and factor out the one piece of test infrastructure (a request-path-logging
   list) that both needed, adding it to the shared `TestHttpEndpoint` helper rather than
   inventing a second parallel fake-server class." The mistake was caught before pushing,
   purely by noticing `git status --short` showed `M` (modified) instead of the expected `A`
   (added) for a file the session believed it was creating fresh — that mismatch is itself a
   cheap, generalizable tripwire.

## Architecture / Mechanism

```bash
# The check that became stale: run once, against the wrong branch, never re-run.
cd /c/projects/taskmanager && ls TaskManager.Api.Tests/ | grep -i github   # -> nothing (repo on main)
# ... later, in the same session ...
gh pr list --repo <github-org>/taskmanager --state all --search "1732"       # -> PR #121 MERGED
git -C /c/projects/taskmanager-3680 show origin/develop:TaskManager.Api/Controllers/GitHubController.cs
# ^ correctly re-read the controller from develop after learning about the merge —
#   but never re-ran the existence check for GitHubApiTests.cs against develop specifically.

# The tripwire that caught it (after the fact, on `git status --short` before committing):
git -C /c/projects/taskmanager-3680 status --short
#  M  TaskManager.Api.Tests/GitHubApiTests.cs      <- "M" for a file the session thought was new!
#  M  TaskManager.Api.Tests/RepoWatchApiTests.cs

# Recovery: pull the pre-overwrite blob straight from the base branch's history.
git -C /c/projects/taskmanager-3680 show origin/develop:TaskManager.Api.Tests/GitHubApiTests.cs \
  > /c/temp/GitHubApiTests_original.cs
# Then: read both versions, merge by hand (keep the original 3 tests + factory shape,
# add the new tests alongside, promote any genuinely-shared test infrastructure — here,
# a "list every request path" capability — into the pre-existing shared TestHttpEndpoint
# helper instead of a second bespoke fake HTTP server).
```

## Implications for Jengo

- This is a sharper, Write-specific corollary of the AGENT_PROGRESS.md destructive-overwrite
  warning already baked into the TODO-dispatch prompt (Read-before-Write for that one
  well-known file) — the same discipline needs to generalize to ANY file a task's own prose
  names by exact filename, not just AGENT_PROGRESS.md. The prompt's existing warning is
  scoped narrowly enough (by filename) that a differently-named file slips through even
  though the underlying risk — Write silently clobbering real prior work — is identical.
- `git status --short` showing `M` instead of `A` for a file the session intended to create
  fresh is a nearly-free, high-signal tripwire: check it right after the first `git add`/
  `git status` following any batch of Write calls, before composing a commit message that
  assumes which files are new vs. modified.
- On any repo with a develop/main split (or generally: any repo where a sibling PR can land
  mid-session), re-run a targeted existence check for each specific filename a task's
  instructions name, against the worktree's actual base commit, immediately before writing to
  it — don't reuse an earlier existence check performed before a relevant merge was
  discovered, even within the same session.

## Actionable Takeaways

1. Before the first `Write` call to a path a task's own "how to test"/"files to change"
   section names explicitly, re-run a targeted existence check (`git show
   origin/<base>:<path>` or `find`) against the worktree's real base commit — not an earlier
   check from before a relevant sibling-PR-merged discovery.
2. After the first `git add`/`git status` of a session, scan for `M` markers on any file the
   session believed it was creating fresh. Treat that mismatch as a stop-and-recover signal,
   the same weight as the AGENT_PROGRESS.md diff-purity check.
3. When recovering from an accidental overwrite of a test file, don't just re-add the
   original tests as a block bolted onto the new ones — look for real shared test
   infrastructure the two halves both need (here: a full list of every mocked HTTP request's
   path, not just the most recent one) and extend the existing shared helper additively
   rather than maintaining two parallel fake-server implementations.

## Connections to Existing Knowledge

- `taskmanager-base-repo-checkout-on-main-gives-stale-file-reads-3655` — the root cause this
  session's stale existence-check traces back to (base repo checked out on `main`, not
  `develop`); this doc covers a different symptom of the same root cause (a Write-time
  overwrite, not a Read-time misdiagnosis).
- The AGENT_PROGRESS.md-specific "append means append, never replace the tail" / "always Read
  before Write" guidance already embedded in the TODO-dispatch prompt — this doc argues the
  same discipline should generalize to any task-named filename, not stay scoped to that one
  file.

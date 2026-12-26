# Review dispatch on a draft PR whose real work is uncommitted in the pool worktree (task 6056)

Date: 2026-10-22. Repo: owner/passwordmanager, draft PR #98, JengoWork board 12.

## What the review found
- Task sat in `review` (implementation_confidence 90) but PR #98 was a DRAFT with one commit that only added 3 lines to AGENT_PROGRESS.md (the plan).
- The first comment claimed code on `feature/6056-bitwarden-provider`, commit `7b2b1f7`, worktree `<jengo-root>\projects_wtjengo-6056-bw` in a "jengo root repo without remote". None of that exists on this host: no E: drive, `<jengo-root>` is not a git repo, the commit hash resolves nowhere.
- The actual work was in the pool worktree `C:\projects\passwordmanager-worktrees\6056-bitwarden-vault-provider` as UNCOMMITTED changes (3 modified + 10 untracked files in `sdk/python`: provider ABC, factory, Jengo and Bitwarden providers, crypto, map, 4 test files). Newest file 2026-10-20 14:27, no process referencing the task: the implementer died before commit/push, yet had already set implementation_confidence and the lane moved on.
- The lane's own automation comment ("handler fire for lane review failed 5 times, HttpClient.Timeout 30 s") is NOT an AUTO-BLOCKED marker and not a verdict; it only means the dispatch retried.

## How it was found (cheap order)
1. `gh pr view` -> isDraft true, file list = 1 file. Draft rule applies: do not review, comment once, move to todo.
2. Do not trust a path or hash quoted in a comment: `ls`, `git cat-file -t <sha>`, `Get-PSDrive`.
3. Look in the repo's `*-worktrees` folder for a directory named after the task id, then `git status --short`, file mtimes (`Sort-Object LastWriteTime`) and a `Get-CimInstance Win32_Process` filter on the task id to tell dead from live.

## Decision
Comment once (where the stranded files are, what is missing, review_confidence 10), PUT `{review_confidence:10,status:todo}` in one call, and leave the worktree untouched so the todo flow resumes it instead of restarting. A reviewer must not commit someone else's unverified, uncommitted code.

## Auth detail (already known, reconfirmed)
Every gh keyring account is invalid and the ambient GH_TOKEN has no access to owner repos. Vault (`vault-api.py credential <project> <id>`, parse from first `{` to last `}`) gave admin+push on owner/passwordmanager; a bash helper script that prints only the password keeps it out of the transcript.

Related: [[abandoned-worktree-verification-evidence-in-temp-not-committed-916]], [[gh-merge-owner-repos-needs-vault-pat-default-token-push-false]] (memory).

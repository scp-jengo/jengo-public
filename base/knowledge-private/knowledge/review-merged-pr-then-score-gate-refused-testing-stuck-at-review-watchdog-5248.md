---
title: A REVIEW session can merge the PR and still leave ClickUp at `review` - the score gate refused the move to testing (missing review_confidence)
source: JengoWork task 5248 (TaskManager board 3), watchdog dispatch 2026-10-14, PR <github-org>/taskmanager #374
type: pattern
date_integrated: 2026-10-14
tags: [watchdog, score-gate, review_confidence, merged-pr-stale-status, taskmanager, loop-counter]
relevance_to_jengo: Adds a third cause to the "PR merged but ClickUp never reconciled" family (STEP 2.E) - not a crash or timeout, but the server's own score gate - and shows which comment on the task identifies it in seconds.
---

# Merged PR, task still `review`: the score gate was the reason, not a dead session

## What happened (task 5248)
1. TODO session built the fix, opened PR #374, moved the task todo -> busy -> review (impl conf 80).
2. A review dispatch followed. It merged PR #374 (20:24Z, squash, zero PR reviews posted) and then
   tried `PUT status=testing`. The server refused: gate `review_confidence`, field empty.
3. The server itself posted a comment on the task, shaped like a human-input request
   ("**What I need from you:** Set the missing score field(s) ... then move this task back to
   'testing'" with `[SCORE GATE] ... One automatic repair attempt was made ... could not satisfy
   the gate` collapsed below). The status stayed `review` - it was NOT moved to `needs input`.
4. Dispatch counter reached 3 on a task that had never been rejected -> watchdog fired.

## Why it is easy to misread
- The auto-posted comment *looks* like a task parked for a human (STEP 1.5 A `needs input`), but the
  status is `review`, so the short-circuit does not fire, and nobody human has to do anything.
- A review session that merges but never supplies `review_confidence` is the same family as the
  "review agent ran `gh pr merge` and the session ended before the ClickUp step" case, just with the
  server as the blocker instead of a crash. Check the comment list for a `[SCORE GATE]` entry newer
  than the merge before assuming a dead session.
- STEP 4.5 earned its keep: the gate comment landed ~1.5 min before my own fix. A comment-count
  re-fetch (6 -> 7) is what revealed that a review session had been alive and had merged.

## Remedy that worked (watchdog, one pass)
1. `gh pr view <N> --json state,mergedAt,mergeCommit` -> MERGED; `git merge-base --is-ancestor
   <mergeCommit> origin/develop` -> exit 0 (fix is on the default branch, not reverted).
2. Independent re-review, so the score is honest and not a rubber stamp: read `git show <mergeCommit>`
   against the task's Done-when list, then `dotnet build --no-incremental` + the targeted tests + the
   full suite on current `origin/develop` (here 12/12 gate tests, 2116/2116 full).
3. `PUT {"review_confidence": 78}` alone, then ONE `PUT {"status":"testing"}`. Read back with a fresh
   GET - my first attempt to parse the status-PUT body (curl -i, headers + body) failed with a JSON
   error even though the PUT had landed, so never trust the parse, trust the GET.
4. One [WATCHDOG] comment (what happened / evidence / what remains for a human).

## Environment traps hit on the way (all already known, re-confirmed)
- Ambient `gh` token on this host is the <ambient-account> account: `gh pr list --repo
  <github-org>/taskmanager` returns `[]` / "could not resolve repository" - not a missing PR. Use vault entry as `GH_TOKEN` for <ci-account> repos.
- `vault-api.py` path with backslashes breaks inside the Bash tool (empty key, silent); use PowerShell.
- Agent log files are named by END time and only written when a session finishes, so a *live*
  session has no log yet; infer liveness from `Get-CimInstance Win32_Process` + the Claude project
  transcripts (`~/.claude/projects/<proj>/<sessionId>.jsonl`) instead.

## Related
- `taskmanager-score-gate-later-stage-field-blocks-todo-testing-jump-3405.md` (TODO dispatch variant)
- `jengowork-score-gate-review-confidence-required-for-testing-lane-transition-1616.md`
- `jengowork-score-gate-review-confidence-blocks-testing-non-code-task-3556.md`
- `concurrent-review-merge-race-second-session-finds-work-already-done.md` (STEP 2.E sibling)

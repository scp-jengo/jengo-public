# TaskManager 5596 - fabricated completions: a "plan-only" requeue note was wrong, the branch already held the implementation (2026-10-16)

## What the task said
Comment 26413 ("Final closer", 22:12) requeued 5596 to `todo` claiming PR #406 was "plan-only: 1 commit, AGENT_PROGRESS.md only - no
safeguard code" and listed a 4-point plan still to build. The branch `feature/5596-fabricated-completion-safeguards` actually held a checkpoint
commit `ebbdb17` (22:10, two minutes BEFORE that comment) with the whole implementation (1.5k lines: `CompletionEvidenceService`, provenance
columns, `UnverifiedCompletionsReport`, `CompletionAuditBackgroundService`, 36 tests, docs) plus two later develop merges at 22:43. Most likely the closer
read a view that predated the push (unconfirmed); the worktree `C:/projects/taskmanager-5596` had it all.

## Lesson
A requeue note that says "nothing built yet" is a claim, not evidence - same family as the fabricated completions themselves. Before writing code:
`git worktree list | grep <id>`, `git log origin/<branch> --format='%h %ad %an %s'`, `git diff origin/develop...HEAD --stat`. Here that turned a
multi-hour rebuild into a verify-and-finish job: clean rebuild, full suite, browser check, one real defect fixed (the branch's new vitest spread
`via` onto an untyped helper, `tsc -b` red; vitest alone passes because it does not type-check).

## What the safeguards are (so the next session does not re-derive them)
- Gate `completion_evidence` (422) on API-key/bearer writes of ANY user: review needs a PR of the task, deployment/testing/acceptance/done a merged
  one, non-code an attachment. Fails closed (`evidence_unverifiable`). Mode `CompletionEvidence:Mode` = enforce (default, typo = enforce) | audit | off;
  Development appsettings = off so the old suite keeps its meaning.
- A personal API key acts as its creator, so a program holding it IS "the owner" in the user row - the 14-10 root cause. Provenance
  (`Channel` + `ApiKeyId`, stamped in `AppDbContext.SaveChanges`) is the only honest answer; the server cannot refuse a human's own key.
- Per the comment in `WorkflowApprovalReCheckApiTests`, the workflow-approval approve route rejects API-key callers (transport-level IsAgent), so the gate there is defence in depth only.
- Residual risks left on the PR: PR matching also accepts a task-id mention in the PR BODY (same as 4599); the 6-hourly sweep is local, so a pasted fake PR
  link needs `?verify=true`; first deploy in enforce refuses agent moves without a task-id PR.

## Local-run traps hit this session
- `dotnet run --no-build` honours `Properties/launchSettings.json` (port 5230, already used by a sibling session) over `ASPNETCORE_URLS`: add `--no-launch-profile`.
- The Development dev user is not an admin, so it cannot mint a personal API key over `POST /api/apikeys` (403); seed `Users` + `ApiKeys` (SHA-256 upper-hex of the
  token) straight into the throwaway SQLite file. Its UI also logs a harmless 403 on `/api/approvals` (admin-only poll) - filter it in a console-error check.
- Kill only the listener PID of your own port (`Get-NetTCPConnection -LocalPort`); `dotnet run` has a parent and a child process.

## Board 3 status path with a confidence hold
`todo -> review` is not an allowed transition (needs `busy` first). With an honest implementation_confidence of 72 < 80 the server writes a hold
(`advance_hold_stage: execute`) and refuses `busy -> review` ("held for human approval"). Do not inflate the score: post the
`**What I need from you:**` comment, then PUT `needs input` (precedent: Meet feed 4969). The server's own `[CONFIDENCE] ... parked for human approval`
comment appears as soon as the score is written.

Related: [[taskmanager-5466-pr327-merged-before-todo-dispatch-sibling-session-claimed-it-board3-has-no-backlog-status]]

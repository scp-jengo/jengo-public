# TaskManager comment gate: "a comment since entering the lane" must mean the MOVER's comment (task 750, round 6)

**Date:** 2026-09-20 | **Repo:** <github-org>/taskmanager PR #143 | **Level:** 2

## What happened
the owner reported (task 750, comment #14644, 6th testing-failed round) that he moved task 3400 from
`needs input` to `refined` and the real-time comment-gate popup never appeared. The prior round had
already answered "gate not deployed yet" (true for the earlier report) and stopped there; this report
named a concrete task URL.

Diagnosis took two calls once the task was resolved: `GET /api/items/3400/activity` showed
`moved backlog->needs input` by Jengo at 12:24:22, `commented` by Jengo at 12:24:34, and
`moved needs input->refined` by the owner six days later. `VerifyGateService.HasQualifyingCommentAsync`
asked "any Commented activity since the task last entered the from-lane?" - Jengo's own explanation,
posted 12 s after moving the task IN, satisfied the gate for the owner's move OUT. The gate was live
and working exactly as implemented; the rule was wrong.

## Root cause (a spec-vs-implementation trap, not a wiring bug)
Every agent that moves a task into `needs input`/`blocked`/`review` posts an explanation right at the
move. So an *any-author* anchor is satisfied by the entry explanation for the whole stay in the lane,
and the exit gate can never fire for a human. the owner's #2923 wording ("an explanation for YOUR
action") already implied per-actor; #4306 ("at least one comment since it was moved to...") was
implemented author-blind.

## Fix
`HasQualifyingCommentAsync(db, item, laneName, actorUserId)` counts only `Commented` rows with
`UserId == actor` (userId 0 stored as null by ActivityLogger, mirrored). All four move paths pass
`UserId`. Side effect: an agent moving a task out of a gated lane now needs its own comment; a
human's answer comment no longer covers it. jengo-agi's own post-session fallback gate is still
any-author (backstop only) - left alone.

## Reusable techniques
- **Resolve a JengoWork URL id**: `/api/v2/task/{publicId}` returns SPA HTML (silent 200). Board
  publicId -> `GET /api/boards` (has `publicId`), then `GET /api/v2/list/{boardId}/task?page=N` and
  match `url` to get the numeric id; then `GET /api/items/{id}/activity` (agent key works) gives the
  full moved/commented/edited trail with actor names. Do this BEFORE theorising about deploy state.
- **A "testing failed: gate didn't fire" report is not proof the gate is broken.** Read the failing
  task's own activity log first; if a qualifying row exists, the *rule* is what needs revisiting.
- **Mutation-check new regression tests**: revert the one-line condition, confirm the new tests (and
  only they) go red, restore. Cheap proof they bite.
- Shared-host flake: `AttachmentsApiTests.Upload_withoutConfiguredRoot_fallsBackToAppDataUploads`
  fails when another session's test run touches the same AppData uploads dir; passes alone and on rerun.
- Bash tool: `python C:\projects\...` inside `$(...)` loses backslashes (empty key, silent unauth
  curl). Use PowerShell for vault-api + REST calls.

## Uncertainty left with the owner
His literal words ("no comment given after it was moved to needs input") do not match task 3400's
data (a comment existed). Author-scoped is the reading consistent with #2923; confidence 66%.
If he meant something else (e.g. only humans' comments, or a fresh comment newer than the last
foreign comment) it needs another round.

Links: [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]],
[[taskmanager-local-dev-bypass-auth-playwright-verification]], jengo-agi PRs #135/#147/#162 (fallback gate).

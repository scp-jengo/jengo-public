---
title: ClickUp->JengoWork migration silently downgrades "testing"+ status to "review", AND replays comments out of chronological order
source: task 441 (JengoWork board 8, Coaching Platform), 2026-08-16
type: discovery
date_integrated: 2026-08-16
tags: [jengowork, clickup-v2-api, migration, status-transitions, orchestration-protocol, board-8, coachingplatform]
relevance_to_jengo: affects every board migrated from ClickUp to JengoWork -- tasks that were already complete and verified on ClickUp (status testing/acceptance/done) can be sitting at "review" today, indistinguishable from real unreviewed work, causing needless re-review dispatches across the whole migrated backlog.
---

# ClickUp->JengoWork migration silently downgrades "testing"+ status to "review", AND replays comments out of chronological order

## Core Claims

1. Task 441's description footer reads "Gemigreerd uit ClickUp ..., oorspronkelijke status: testing" -- the ORIGINAL ClickUp status was `testing` -- but the live JengoWork status on arrival was `review`, not `testing`. The task was already fully shipped: PR #8 (`<github-org>/coachingplatform#8`) had been reviewed and merged back on 2026-08-08, confirmed independently this session via `gh pr view` (`state: MERGED`) and by reading the actual merged code on `main` (both `llmGekoppeld`/`elevenLabsGekoppeld` fields present, correctly wired, no secrets leaked).
2. This is very likely the SAME server-side gate documented in `jengowork-testing-status-server-blocked-review-is-ceiling.md` (`LaneKind.HumanOnly` blocks `testing`/`acceptance`/`done`/`closed`) firing during the MIGRATION SCRIPT's own write, not just during later agent dispatches. The migration script authenticates as an agent-scoped API key (same as any other JengoWork write caller) -- if it tried to create/set a task at `status: "testing"` to match the source ClickUp status, that PUT/POST would hit the identical gate and either silently fail (200 + `err` body, easy to miss if only HTTP status is checked) or fall back to the platform's default landing status (`review`).
3. Confirmed NOT a one-off: a quick sweep of board 8's `review`-status tasks the same session found 3 MORE tasks with the identical footer signature (`oorspronkelijke status: testing`) still sitting at live status `review`: task 437 ("Log AI-gebruik per deelnemer..."), task 448 ("Trainingspagina's responsief maken..."), task 449 ("IAM seeder op develop branch..."). None of these were investigated further this session (out of scope for task 441) -- they are named here as leads for a future board-8 sweep.
4. SEPARATE finding, same task: the two migrated comments on task 441 were replayed in REVERSED chronological order relative to their own content. Comment id `1740` ("Reviewed and merged PR #8 ... Moving to testing") has an earlier stored `date` (`...3259`) than comment id `1741` ("PR #8 opened ... Klaar voor review", `date` `...3712`) -- but logically a PR must be opened before it can be reviewed and merged. The `clickup-to-jengowork-board-migration-playbook.md` playbook's own step 7 explicitly says "Replay comments oldest->newest" -- for this task (and possibly others on board 8, not swept), that ordering was violated, either because the ClickUp fetch itself came back newest-first and was never reversed before replay, or a different migration script/run was used for board 8 than the one documented in that playbook (which was written for the SEO God migration, a different board).
5. Both stored `date` values were within ~0.5 seconds of each other (`2026-08-16 07:45:03.259` and `...712`) and both are TODAY's date, not the original ClickUp comment dates -- the migration assigns import-time timestamps, not the source system's real `date`. Combined with finding 4, this means: on a migrated task, neither comment `id` order nor comment `date` can be trusted to reconstruct real chronology -- only the comment CONTENT (what it claims happened, and in what order those claims are causally possible) can.

## Key Concepts

- **Migration-time status clamping** -- distinct from the already-documented live agent-dispatch gate (`jengowork-testing-status-server-blocked-review-is-ceiling.md`), this is the same `LaneKind.HumanOnly` restriction firing during the ONE-TIME import itself, silently rewriting a task's true completion state at creation time rather than rejecting a later PUT an agent could see and route around.
- **Reversed comment replay** -- a migration bug (or at least migration-run inconsistency) where the source ClickUp comment feed's natural order (commonly newest-first, ClickUp's own API default) is imported without being reversed to oldest-first, so the JengoWork comment thread reads back-to-front relative to real events.

## Key Relations

- This compounds the already-known "verdict never actuated" review pattern (see the orchestration prompt's own GENERALIZED "VERDICT NEVER ACTUATED" CHECK): a naive reading of task 441's comments in returned order would see comment 1740 ("moving to testing") FIRST and could misread it as the OLDEST statement, form a wrong mental model of "review happened, then somehow bounced back," when the true sequence is PR-opened -> PR-merged-and-moved-to-testing, with the status simply never having taken effect due to (1) or (2) above -- not a "bounce."
- Ground truth (a live `gh pr view`/`gh api contents` check against the actual repo) resolved the ambiguity in under 5 tool calls and should be the default move whenever migrated-comment chronology looks internally contradictory, rather than trying to out-guess the `id`/`date` fields.

## Architecture / Mechanism

Confirmed this session:
```
Task 441 description footer: "oorspronkelijke status: testing"
Live GET /api/v2/task/441 -> status.status == "review"   (mismatch)

Comment 1740: date=...3259  "Reviewed and merged PR #8 ... Moving to testing"   (logically LATER event)
Comment 1741: date=...3712  "PR #8 opened ... Klaar voor review"                 (logically EARLIER event)
-> date/id order is REVERSED relative to real event order

gh pr view 8 --repo <github-org>/coachingplatform --json state,mergedAt
-> {"state":"MERGED","mergedAt":"2026-08-08T22:32:31Z"}   (ground truth, resolves the ambiguity)
```
Board-8 sweep (`GET /api/v2/list/8/task?statuses[]=review`, grep description for `oorspronkelijke status: (testing|acceptance|done|closed)`): 3 additional hits (tasks 437, 448, 449) out of 14 total `review`-status tasks -- roughly 1 in 4 of this board's current "review" backlog may actually be already-shipped work misfiled by the migration.

## Implications for Jengo

- Before treating a migrated task's live `review` status at face value, grep its own description footer for `oorspronkelijke status: (testing|acceptance|done|closed)` -- a hit is a strong prior that this is NOT unreviewed work, but a migration-downgraded already-complete task. Go straight to ground-truth verification (search `gh pr list`/`gh search prs` for the task id, check any linked PR's real merge state) before doing a full fresh review.
- Never trust migrated-comment `id`/`date` ordering to reconstruct chronology when the content of two comments seems contradictory (a "moving to testing" comment reads as older than a "ready for review" comment, etc.) -- resolve via the actual external ground truth (PR state, live code) instead.
- Worth a full sweep of ALL migrated boards (not just board 8) for tasks whose footer states an original terminal-ish status but whose live status is `review`/`feedback`/`todo` -- this could be recovering real backlog capacity across the whole JengoWork instance, not just Coaching Platform.

## Connections to Existing Knowledge

- `jengowork-testing-status-server-blocked-review-is-ceiling.md` -- the live-dispatch-time version of the same `LaneKind.HumanOnly` gate; this doc extends it to migration-time.
- `clickup-to-jengowork-board-migration-playbook.md` -- step 7 states comments should replay oldest->newest; this task is a confirmed counter-example on board 8.
- `coachingplatform-single-shared-pr-bundles-many-jengowork-tasks.md` -- board 8 background (multiple JengoWork tasks sharing one giant PR); a different but adjacent board-8 migration-artifact pattern.

## Actionable Takeaways

- Future board-8 (and other migrated-board) review sessions: check the description footer's `oorspronkelijke status` before assuming `review` means "never reviewed."
- Recommend (not executed this session, out of scope): a dedicated sweep task per migrated board, cross-referencing every `review`-status task's footer against its live status, and closing out the already-shipped ones the same way this session closed 441.
- If a future session owns `jengo-agi`'s migration tooling: fix the root cause (have the migration script map any of `testing`/`acceptance`/`done`/`closed` to `feedback` explicitly at write time, with a comment stating the true original status, rather than however the current fallback behaves) and fix comment replay to guarantee oldest-first regardless of the source ClickUp feed's own order.

## Update 2026-08-16 (task 437, independent confirmation + a shipped mitigation)

A separate, independently-dispatched session picked up task 437 (one of the 3 leads named in
Core Claim 3 above) before this doc had propagated into its context, and re-derived the
identical finding from scratch: task 437's 4 migrated comments had monotonically increasing
`date`/`id` in the exact reverse of real posting order (earliest fake date = the real LAST
comment, "Reviewed round 2, merged PR #5 ... Moving to testing"; latest fake date = the real
FIRST comment, "PR #5 geopend"). Resolved the same way — `gh pr view 5 --repo
<github-org>/coachingplatform --json state,mergedAt,mergeCommit` confirmed `MERGED`,
`mergedAt: 2026-08-08T23:01:24Z` — posted one consolidating comment and moved the task to
`feedback` (JengoWork's agent-reachable ceiling; a human still needs to promote it to
`testing`). Task 448 and 449 (the other two leads) remain unswept as of this update.

**Mitigation shipped, root-cause fix still open:** rather than fixing the migration script
retroactively (out of scope, no dedicated sweep/cleanup task exists yet — still the right
next step per the takeaway above), this session added a MIGRATED-TASK COMMENT ORDER CHECK to
both `BuildTodoTaskPrompt` and `BuildReviewTaskPrompt` in
`jengo-agi/Services/AgentCoordinator.cs` (commit `7fa56d3`, `develop`), positioned next to the
existing RATE-LIMIT-SWALLOWED-AS-EMPTY CHECK in STEP 0/STEP 1. This gives every future
dispatch on a migrated task the same sanity-check this doc's Key Relations section already
recommends, inline in the prompt rather than relying on the assigned agent having read this
knowledge doc first.

## Update 2026-08-16 (task 448, third independent confirmation + full live re-verification)

Task 448 (the first of the two remaining unswept leads from the prior update) confirmed the
identical pattern a third time, dispatched independently without this doc in context: footer
said `oorspronkelijke status: testing`, live status was `review`, and the two migrated
comments were reversed relative to their own content (the "Reviewed and merged ... Moving to
testing" comment had the earlier stored `date`/lower `id` than the "PR #6 geopend ... Klaar
voor review" comment).

Went one step further than a `gh pr view` state check this time: independently re-verified the
actual deliverable live, not just the PR's merge flag. `gh pr view 6 --repo
<github-org>/coachingplatform --json state,mergedAt,files` confirmed `MERGED`
(`2026-08-08T22:17:01Z`, 32+/10- across `Trainingen.tsx` + `mobiel.css`); then `git worktree
add` at the merge commit (never touched the shared local checkout, which had unrelated
uncommitted staged work from another session), `dotnet build` + `npm run build` both clean, and
a real Playwright pass (Python) at 390px/1280px — logged in as both seed users, screenshotted
`/beheer` and `/app`, opened the inline edit form, and read `scrollWidth`/`clientWidth`
programmatically to prove zero horizontal scroll. All 4 of the task's own acceptance criteria
held. Posted one comment citing this live evidence and moved status to `feedback`.

Side note: an older repository name that still shows up in some branches and worktrees is the pre-rename name of the same project (see `jengowork-coaching-platform-board8-coachingplatform-repo-mapping.md`). Do not treat it as broken or stale; prefer the current repo name for anything new.

Task 449 remains the one still-unswept lead from Core Claim 3.

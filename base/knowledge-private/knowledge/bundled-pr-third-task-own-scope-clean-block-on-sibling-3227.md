---
title: Bundled multi-task PR — a task whose OWN scope is verified clean still can't move to testing if a sibling's CHANGES REQUESTED blocks the shared merge
source: JengoWork task 3227 (jengo-cloud-workspace, board 31), PR #25 (bundles #3227/#3228/#3229), review session, 2026-09-11
type: pattern
date_integrated: 2026-09-11
tags: [review-checklist, bundled-pr, multi-task-pr, status-transition, jengo-cloud-workspace]
relevance_to_jengo: direct follow-on to bundled-multi-task-pr-bug-attributed-to-wrong-sibling-task-3228.md
  — covers what to do with the THIRD task in the same bundle once the bug has already been
  correctly attributed to two of the three.
---

# Bundled PR, third task: own scope clean, but the shared PR still can't merge — use `blocked`, not `todo` or `review`

## Core Claim

`jengo-cloud-workspace` PR #25 bundles three JengoWork tasks (#3227 provider detection,
#3228 registry enrichment + reboot-recovery, #3229 scriptable CLI). A prior review session
(task 3229's dispatch) found a real bug (`resumeSessionId` dedup missing the `recoverable`
state) and — after a follow-up session corrected the attribution — filed it against #3228's
own scope, moving both #3228 and #3229 to `todo`. This session reviewed #3227, the third
bundled task, whose own scope (`portal/providers.js`, `GET /api/providers`,
`GET /api/providers/{p}/sessions`, boot-time detection log) is a completely different, clean
slice of the same diff — labeled `taak #3227` in its own source comments, distinct from the
`taak #3228` code that has the bug.

Independently re-verified #3227's own scope from scratch (not just re-read the prior
session's claim): fresh `npm test` (63/63 pass, unchanged), plus a live E2E round-trip on a
scratch `JENGO_NO_AUTH=1` instance with a stubbed `claude.cmd` on `PATH` and a fake
`~/.claude/projects/<dir>/<uuid>.jsonl` — confirmed `GET /api/providers` correctly reports
`installed`/`version`/`authenticated`/`nativeSessions`, `GET /api/providers/claude/sessions`
correctly returns the session uuid/projectDir/mtime with an `attachedTo` annotation, the
boot-time log line fires, and none of it required reading the (deliberately empty) stub
credentials file's contents. #3227's own code is genuinely correct and complete.

But PR #25 is **one shared PR** for all three tasks — there is no way to merge #3227's slice
independently of #3228/#3229's. Since the PR's head SHA was unchanged from the CHANGES
REQUESTED review (the fix hadn't landed yet), merging now would ship the known #3228 bug.

## Decision and why

Moved #3227 to `blocked` (not `todo`, not left in `review`), with a comment stating: own
scope verified clean (tests + live E2E), the shared PR is blocked by the sibling #3228 fix,
no action needed on #3227's own code.

Rejected alternatives:
- **`todo`** — would be a false signal that #3227's own implementation needs rework. It
  doesn't; the defect is entirely in code the task's own scope never touches.
- **Leave at `review`** — violates the standing "always transition it" rule, and doesn't
  communicate anything the next dispatch couldn't already see for itself.
- **Approve + move to `testing`** — would be factually wrong: nothing has merged, so nothing
  is actually in a testable state yet. `testing` status must mean "shipped and verifiable,"
  not "this slice looked fine in isolation."

`blocked`, referencing the specific sibling task ID, is the correct fit here for the same
reason the existing STACKED-PR-ON-A-DIFFERENT-TASK'S-BRANCH review-checklist branch uses it:
review is genuinely complete, the remaining obstacle is external to this task's own scope and
already correctly filed elsewhere, and crossing scope to fix the sibling's bug from this
task's own review session risks colliding with whichever session picks up #3228. The only
difference from that existing pattern is the mechanism — there it's a *stacked* PR chain with
a deleted base branch; here it's a single PR literally bundling three tasks, so the "shared
resource" is the one PR/branch itself, not a base-branch dependency.

## Detection heuristic for future reviews

When reviewing one task (`T`) out of a bundled multi-task PR:
1. Check the OTHER bundled task IDs' current status and comment threads first — a sibling
   already at `todo`/`blocked` with an open CHANGES REQUESTED finding on the SAME PR means
   the PR as a whole cannot merge yet, regardless of what `T`'s own review finds.
2. Independently verify `T`'s own scope anyway (grep the diff/code comments for `T`'s own
   task-ID label per the attribution-check in
   [[bundled-multi-task-pr-bug-attributed-to-wrong-sibling-task-3228]]) — don't skip review
   just because a sibling already has a finding; `T`'s own slice needs its own independent
   confirmation, and a bundle can have MULTIPLE independent bugs across different tasks'
   scopes.
3. If `T`'s own scope is clean: don't approve-and-merge (nothing can merge yet) and don't
   send `T` to `todo` (misattributes the sibling's defect). Post a comment naming the
   verification performed and the specific blocking sibling task ID, then set `T` to
   `blocked`.
4. If `T`'s own scope ALSO has a defect: treat it as an ordinary CHANGES REQUESTED on `T`
   itself (`todo`), independent of the sibling finding — don't let the sibling's already-filed
   issue crowd out a second, real issue in a different task's own code.

## Connections to Existing Knowledge

- [[bundled-multi-task-pr-bug-attributed-to-wrong-sibling-task-3228]] — the attribution check
  this session applied before concluding #3227's own scope was clean.
- [[jengo-cloud-workspace-resume-dedup-misses-recoverable-state-3229]] — the original bug's
  technical root-cause analysis (unchanged, not re-derived here).
- [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — this repo's general
  bundled-PR convention (`feature/foundation`-style multi-task PRs are the norm here).
- The standing review checklist's STACKED-PR-ON-A-DIFFERENT-TASK'S-BRANCH branch (Step 2 of
  the review protocol) — same "don't cross scope, set `blocked`, name the upstream task" shape,
  different trigger mechanism (shared PR vs. deleted stacked base branch).

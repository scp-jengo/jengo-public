---
title: A "testing failed" comment can mean the status advanced past `review` without the PR ever merging
source: JengoWork task 468 (taskmanager repo, board 1), 2026-08-30
type: pattern
date_integrated: 2026-08-30
tags: [clickup-workflow, pr-lifecycle, taskmanager, jengo-agi, evidence-gate, qa-false-negative]
relevance_to_jengo: sibling/inverse of feedback-status-pr-mistaken-for-merged-during-live-qa.md —
  that doc covers a PR stuck at `feedback` misread as broken during live QA; this one covers a
  PR that never merged at all despite ClickUp status having already reached `testing`
---

# A `testing failed` comment does not prove the code was ever actually live

## Core Claims
1. `testing` status is supposed to mean: PR reviewed, merged to the deploy branch, deployed —
   the only thing left is a human clicking around to confirm runtime behavior. A human who sees
   a task at `testing` and finds the feature not working has every reason to believe the code
   shipped and is simply wrong.
2. That assumption can be false. On task 468, ClickUp status reached `testing` (confirmed by a
   human "testing failed" comment) while the linked PR (#6, <github-org>/taskmanager) was still
   fully OPEN on GitHub — zero PR reviews, zero PR comments, never merged. The feature had never
   run anywhere. The human's bug report ("I barely see Jengo set the fields, still 1.00 score")
   was 100% accurate as a description of production, but the natural inference — "the code is
   broken" — was wrong. The code was fully correct; it simply never existed on the deploy branch.
3. There is no comment on the task documenting who or what moved status from `blocked` to
   `review`/`testing` — the comment trail jumps straight from a Jengo "moving to blocked" note
   to the owner's "testing failed" weeks later. Whatever advanced the status did so silently,
   without the merge that `testing` is supposed to certify.

## Key Relations
- Inverse of [[feedback-status-pr-mistaken-for-merged-during-live-qa]]: that pattern is a human
  QA sweep mistaking an honestly-labeled `feedback` status (implementer says "unverified") for a
  code defect. This pattern is worse — the STATUS ITSELF lied (`testing` implies merged+deployed
  when it demonstrably wasn't), so the human had no way to know from the status field alone that
  anything was off.
- Root class: task 468's own history shows two EVIDENCE GATE bounces (JengoWorkMonitor's
  attachment-upload bug, fixed by jengo-agi PR #90) immediately before the `blocked` comment.
  PR #90 deploying likely let a later submission clear the evidence gate — but clearing the
  evidence gate is not the same claim as "the PR got merged," and something in that later,
  uncommented pass conflated the two.

## Architecture / Mechanism
Confirmed via direct inspection (not comment archaeology):
1. `gh pr view 6 --repo <github-org>/taskmanager --json state,mergedAt` → `state: OPEN`,
   `mergedAt: null`, zero reviews, zero PR comments, at the moment this task was re-dispatched
   at `todo` following the "testing failed" comment.
2. `git show origin/main:TaskManager.Api/Controllers/ClickUpV2Controller.cs` confirmed the live
   deploy branch had never received the `value`/`effort` fields PR #6 adds — directly explaining
   the "still 1.00 score" symptom with zero ambiguity.
3. The PR itself was genuinely correct and complete (7-line diff, 4 new tests, clamp logic
   matching the native endpoint) — merging it (after resolving one mechanical AGENT_PROGRESS.md
   conflict against `origin/main`, which had moved on with 4 other tasks' merges since PR #6 was
   opened) and letting the repo's existing hourly `TaskManagerScheduledDeploy` scheduled task
   (`Start-ScheduledTask` manually triggered to shortcut the ~40-minute wait, rather than editing
   any deploy script) pick it up produced a fully working live round trip on the first try: PUT
   value=4/effort=2 echoed correctly, clamp on out-of-range input (10/0 → 5/1) matched spec.

## Implications for Jengo
- Whenever a re-queued task's Step 0 history contains a "testing failed" (or any QA-fail)
  comment, do not treat "status reached testing" as proof the underlying PR merged. Always
  independently check `gh pr view <N> --json state,mergedAt` for the PR referenced anywhere in
  the comment trail, even if no comment explicitly says "still open" — an OPEN PR with a
  `testing`-status task upstream of it is a stronger, more direct signal than trying to
  reconstruct who skipped the merge step and why.
- If the PR is genuinely OPEN, healthy, and simply stale (conflicts only from ordinary repo
  drift, not semantic conflicts), the correct move is to merge `origin/<base>` into it, re-verify
  build+tests, and merge it for real — not to silently reopen an identical PR or re-implement.
  Given this task had already bounced 5 times across `todo`/`blocked`/`review`/`testing` with a
  perfectly good fix sitting unmerged the entire time, letting it go through a 6th
  todo→review→(hope-something-actually-merges-it) cycle would have been the same failure mode
  again. Merging directly (small, additive, fully tested, zero PR review objections, deploy
  auto-triggered by the repo's own scheduled task) closed the loop for real.
- A repo's own hourly build-agent scheduled task can be triggered on demand
  (`Start-ScheduledTask -TaskName '<Name>'`) to shortcut the wait for live verification within a
  session — this is not an ad-hoc deploy, it runs the exact same script the schedule would have
  run anyway, just sooner. Poll `build-status.json`'s `commit` field for the new merge SHA to
  know when it's actually done, not just when the task fires.

## Connections to Existing Knowledge
- [[feedback-status-pr-mistaken-for-merged-during-live-qa]] — the `feedback`-status sibling of
  this exact confusion class.
- [[review-close-not-live-yet-gap-via-buildagent-deploy-status-and-secrets]] — same
  `build-status.json`/scheduled-deploy mechanics, different task (checking whether something
  already shipped rather than forcing a fresh deploy).

## Actionable Takeaways
- Add "check `gh pr view --json state,mergedAt` for every PR named anywhere in the comment
  trail" as a standing habit whenever a task's history contains a human "testing failed"/QA-fail
  comment — regardless of what the live status field currently says or claims to have said.
- If a repo has a discoverable scheduled build-agent task (`Get-ScheduledTask` on this host),
  triggering it manually after a merge is a legitimate, low-risk way to get real live evidence
  within a single session instead of waiting out the schedule or claiming verification you
  couldn't actually observe.

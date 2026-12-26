---
title: TaskManager 5683 - the Restricted-board switch only exists on an open PR; admin report-surface map; JengoWork snaps Value/Urgency to a Fibonacci scale
source: JengoWork task 5683 (board 3, TaskManager), dispatched as TODO while the task sat in `prioritization backlog`, 2026-10-16
type: discovery
date_integrated: 2026-10-16
tags: [taskmanager, jengowork, prioritization-lane, worklog, billing, restricted-board, admin-override, task-4822, pr-437, score-fields, fibonacci]
relevance_to_jengo: Gives the refinement/implementation session of 5683 a verified map of every admin-bypass site and the predecessor trap, and stops triage comments from quoting scores the server did not store.
---

# 5683 - keep Restricted boards out of admin worklog reports (triaged V5 / E5 / U3 / IC72)

No code, worktree or PR: the lane only scores (same dispatch-label trap as 5466, 5465, 5454: prompt says TODO, live status says `prioritization backlog`). Moved to `prioritized`, which the server shows as lane `schedule backlog`.

## Premise trap: the Restricted flag is not on develop
- `Board.Restricted`, `PUT /api/boards/{id}/restricted` and the restricted-aware `BoardAccessExtensions` (`HasBoardAccessCoreAsync`, `AccessibleBoardIdsCore`, `HasBoardLevelAsync`) exist ONLY on PR #437 (`feature/4822-projects-phase2-sharing`, OPEN, mergeable). `git grep Restricted origin/develop` finds nothing of it.
- Task 4822 sits at `needs input` (confidence hold 72 < 80). Its own comment says the switch was built as option B and that if the owner answers A on task 4821 "the switch drops out" - then 5683 is obsolete. So 5683 has a hard predecessor (PR #437 merged) AND an unanswered upstream A/B/C. Schedule it only after both.
- Do not stack a 5683 branch on the PR branch (series rule: base on develop, test against a throwaway combo worktree).

## Where admins bypass the board filter (structural map, verified on the PR branch)
Admin viewers skip the per-board filter in several layers: the shared report query builders, the estimate rows, the overview counts, the CSV exports, the raw worklog lists, the period summary and the billing services. The report controller already passes a restricted-aware accessible-board set, but the service ignores it for admins. The lesson: when a new visibility switch is added, enumerate every read surface that special-cases the admin role (reports, exports, summaries, billing), not only the primary list.

## Design notes for the implementer
1. Do NOT hand admins `AccessibleBoardIds` as an allow-list: entries with no board and entries of deleted boards would drop out, changing unrestricted behaviour. Carry a hidden set instead (restricted boards where the viewer has no explicit `BoardAccess` row) and exclude those ids.
2. Totals stay consistent only if the filter sits in the shared query builders (`LiveEntries`/`Runs` and the estimate item set), not per report.
3. Billing: recommended to list with a reason, not filter. An invoice built from a viewer-filtered set is incomplete and differs per admin; a real fix touches ~10 sites and moves effort from 5 to 8-13. Needs the owner's nod or an explicit statement in the PR.

## JengoWork score fields snap to a Fibonacci scale
`PUT {value:6, urgency:4}` stored 5 and 3. `EstimateScale.Snap` takes the NEAREST step of 1, 2, 3, 5, 8, 13, 21... and a tie goes to the lower one (4 is equidistant from 3 and 5, so it became 3; 6 is nearer 5 than 8). Urgency uses the same snap. The 200 response does not say so. A triage comment written before the read-back quoted 6/4 and could not be deleted (comment DELETE is 405 on JengoWork) - a correction comment was needed. Rule: pick scale values up front (1, 2, 3, 5, 8, 13...), or PUT first, read the stored numbers back, and only then write the comment.

## Links
- taskmanager-score-field-extension-pattern-urgency-4478.md (EstimateScale.Snap location)
- taskmanager-5465-flaky-attachment-inline-viewer-test-shared-app-data-uploads-startup-self-heal-triaged-v3-e3-u5.md (same lane pattern)
- taskmanager-5454-eh03-hardening-five-residuals-verified-gate-semaphore-not-reentrant-triage-v5-e5-u3.md (sibling calibration V5/E5/U3)

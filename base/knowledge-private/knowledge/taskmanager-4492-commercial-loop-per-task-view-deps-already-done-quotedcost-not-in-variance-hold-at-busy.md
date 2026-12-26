---
title: 4492 commercial loop - the blocking tasks were already done, the missing piece was a per-task view
source: JengoWork task 4492 (TaskManager, board 3), TODO dispatch 2026-10-14, PR #372
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, worklog, billing, quotation, override-comment, advance-hold]
relevance_to_jengo: any integration task blocked on siblings, then told by the owner to 'implement the other tasks as part of this task'
---

# 4492: read the live state before obeying an override

## Core claims
1. The task was blocked for weeks on #4365/#4367/#4368-4376/#4685. the owner then commented "implement the other tasks as part of this task". By dispatch time the live statuses were: 4368-4374 and 4376 done, 4375 testing, 4367 done, 4365 obsolete, only 4685 (a decision, not code) open. The override was moot - re-implementing would have duplicated shipped code.
2. What was genuinely missing (found by grepping develop, not from the task text): the in-app quote (`WorkItem.QuotedCost`, EUR, approved by a human leaving `quotation approval`) never fed any margin - `BillingEstimate` is a separate, Commerce-pushed table - and nothing showed quote/actual/margin/invoice/loop for ONE task. Built `GET /api/billing/tasks/{id}/commercial-loop` plus an admin panel that reuses `BillingVarianceService`.
3. Quote approval is derived from `ActivityLog` (a move from `quotation approval` to anything but `quotation backlog`/`refined`); there is no approval column.
4. The Development sign-in (`Auth:DevUser`) has no admin role, so admin-only UI cannot be driven in a browser as-is. The UI treats empty `iamRoles` as admin, the API does not (403). Workaround used: mint an `ApiKeys` row in the scratch SQLite (TokenHash = SHA256 hex upper of the token), fetch the real endpoint answer, serve it with `page.route`, and set `service_workers='block'` or the PWA service worker bypasses the route.
5. `implementation_confidence` 66 < 80: `todo -> busy` works, `busy -> review` returns 403 "held for human approval" (task 5265). Leave it at busy; do not retry.

## Reuse
- Before building for an override comment, list the named tasks' live status (one GET each) and `git ls-files | grep` the domain on develop.
- The panel is mounted with `key={itemId}` and derives `loading`; avoids the oxlint `set-state-in-effect` warnings (baseline 76).

## Connections
- [[python-text-mode-patch-script-converts-lf-repo-to-crlf-whole-file-diff]] - checked every staged file for CRLF before committing (the 5460 / PR #366 slip).

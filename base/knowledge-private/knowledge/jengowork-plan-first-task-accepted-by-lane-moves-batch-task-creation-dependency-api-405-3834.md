---
title: A plan-first task can be "accepted" by lane moves plus a non-choice comment; batch-creating its follow-up tasks on JengoWork (dependency API is 405)
source: JengoWork task 3834 (Password Manager board 12), TODO session 2026-09-24
type: discovery
date_integrated: 2026-09-24
tags: [jengowork, planning-task, decision-gate, task-creation, dependencies, evidence-gate]
relevance_to_jengo: plan-first tickets ("write a plan, attach as PDF, create the tasks after acceptance") come back to a TODO session with an answer that is not the A/B/C the plan asked for. Knowing how to read that, and how to fan out 13 linked tasks safely, avoids both a stall and a wrong-scope build.
---

# Plan-first task 3834: reading the acceptance, creating T1-T13

## Core Claims

1. The plan (5-page PDF, options A/B/C, decisions 2-6, tasks T1-T13) was left at `needs input` on 2026-09-20. the owner's answer on 2026-09-23 was NOT "A" or "go with the recommendations": it was one comment ("we need the functionality to handle this technically, the actual structure will come later") plus two lane moves by him, `needs input -> refined` (same second as the comment) and `refined -> todo` 17 minutes later. The lane moves are the clearest go-ahead signal; the comment scopes it (mechanism now, org data later = decision 4 deferred).
2. `GET /api/items/{numericId}/activity` shows WHO moved a task between lanes and when. A `todo` that a human put there (not the status reconciler) is an explicit dispatch, so a `needs input` task that reappears at `todo` should be read as "answered", then the comment thread read for what exactly was answered.
3. `POST /api/v2/task/{id}/dependency` returns **405** on JengoWork (no formal dependency links). Dependencies between created tasks can only live in the description text ("Depends on: T2 (#4057)"), so create tasks in dependency order and embed the real ids.
4. The `/api/items/...` routes take the numeric task id (3834), not the frontend URL slug (`0R68EUJsGY`); the slug in a URL returns the SPA HTML with HTTP 200.
5. A plan item whose premise the human deferred (T4 = "seed the org chart") should be rewritten, not created verbatim and not silently dropped. Here T4 became "map vault users/API keys to IAM principals + IAM resolver client", the technical part the next task (T6) still needs. State the rewrite openly in the comment.

## Mechanism (what worked)

- One throwaway script file (Write tool, ASCII only, `requests`), idempotent: it first lists the board's tasks and skips titles that already exist, then creates in dependency order (T1, T2, T5, T3, T4, T6 ...), asserts the POST response's `id`, `name` and `list.id` match what was sent (cross-contamination guard, see [[jengowork-task-create-put-concurrent-cross-contamination]]), and sleeps 1 s between creates.
- Status `backlog` on creation (refinement pipeline, then a human moves to todo) - nothing gets built on an inferred acceptance without another human step.
- Each description follows the parent's format: Problem / Solution / Done when (checkboxes) / How to test / How to review / Technical notes, plus a header linking back to the parent task and quoting the accepted decisions. Multi-repo items go on the board of their primary repo, other repos named in the text.
- Afterwards: read back every created task (board, status, link to parent, all sections, no `??`/non-ASCII), attach an evidence markdown (`POST /api/items/{id}/attachments`, multipart `file=`) so the evidence gate sees a real file, tick the parent's Done-when boxes, post the result comment and the confidence comment, then `PUT {implementation_confidence, status: review}` in one call (no 422 on this transition).
- Boards used: 44 Identity and Access Management System (iam-system), 12 Password Manager, 1 Jengo AGI (jengo-agi + vault-api.py caller).

## Implications for Jengo

- When a plan-first task returns with an answer that is not one of the offered options, do not bounce it back to `needs input` (see [[stalled-design-decision-gate-resolve-with-documented-default-749]]): act on the recommended default where the human's own words and lane moves point at it, say plainly how the answer was read, and keep the action reversible (backlog tasks, nothing built) so a one-line "no, B" costs almost nothing.
- Never seed or hard-code data the human explicitly deferred (here the org chart); make the mechanism data-driven and say who enters the data later.

## Connections

- [[iam-hierarchy-approver-routing-gap-vault-approval-machinery-3834]] (the current-state map the plan and the T-tasks rest on)
- [[passwordmanager-mandatory-approval-reason-breaks-unattended-callers-1650]] (why T9 exists: additive change for unattended callers)
- [[jengowork-comment-crossrefs-task-by-frontend-url-slug-resolve-via-list-dump-1628]] (slug vs numeric id)
- [[jengowork-f24-evidence-gate-wrong-attachment-endpoint-459]] (evidence attachment endpoint)

## Actionable Takeaways

- Created tasks: T1 4056, T2 4057, T3 4059 (board 44); T4 4060, T5 4058, T6 4061, T7 4062, T8 4063, T10 4065, T11 4066, T12 4067, T13 4068 (board 12); T9 4064 (board 1). Phase 1 = T2, T3, T4, T5, T6, T7, T9.
- If the owner later says the routing should live fully in IAM (option B) or only in the vault (C), T3/T4/T6 are the tasks to rewrite; T1, T2, T5 stay valid either way.
- T6 and T11 are 13 points each; refinement should consider splitting them.

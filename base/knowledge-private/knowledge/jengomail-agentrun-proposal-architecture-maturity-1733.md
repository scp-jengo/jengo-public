---
title: JengoMail's AgentRun/Proposal/Policy pipeline is already fully built (Fase 4/5 done) - one entry point, no proposal-count cap, no Archive convention
source: Task 1733 (mailbox processor button refinement)
type: pattern
date_integrated: 2026-09-09
tags: [jengomail, refinement, architecture, agentrun, proposal, approval-gate]
relevance_to_jengo: prevents re-scoping a JengoMail feature as "build from scratch" when the approval-gated agent pipeline already covers most of the work; flags a real safety gap (no proposal-count cap) for any future autonomous-trigger feature
---

# JengoMail: the approval-gated agent pipeline is production-grade already; only the trigger and a run-size cap are missing

## Core Claims

1. `docs/ARCHITECTURE.md`'s "Fase 4/5" (AI write-actions with approval, policies, proposals-inbox,
   agent-continuation) is not aspirational - it is fully implemented. `AgentRun`
   (`JengoMail.Api/Models/Entities.cs:91-100`), `AgentService.StartOrContinueAsync`
   (`AgentService.cs:154`), and `ProposalExecutionService` together implement a real
   propose-then-approve-then-execute loop with a resumable `ConversationJson`.
2. There is exactly ONE code path that starts an `AgentRun`: `ChatController.Send` on a
   user-typed message (`ChatController.cs:45-53`). None of the four registered
   `BackgroundService`s (RuleSweep, EmbeddingIndex, StyleProfileRefresh, PolicySuggestionSweep,
   `Program.cs:46-49`) ever call it. Any feature that wants the AI to act without the user
   typing a prompt (a button, a schedule, an inbound-webhook trigger) is genuinely new work,
   even though the run+approval machinery underneath it is not.
3. Action types already wired end-to-end (enum + tool def + executor + summarizer):
   `create_draft`, `send_mail`, `move_message`, `delete_message`, `move_messages`,
   `delete_messages` (bulk, added in ticket 1502), `mark_message`, `create_folder`,
   `delete_folder`, `create_rule`, `create_policy`, `create_jengowork_task`,
   `create_calendar_event`. Bulk variants exist ONLY for move/delete - not mark, not
   create_folder.
4. No safety cap on proposals-per-run exists. `AgentService.MaxToolIterations = 15`
   (`AgentService.cs:19`) bounds the tool-call loop, and `search_messages` clamps `take` to
   1-100 (`MailboxService.cs:276`), but nothing stops a single run from generating far more
   than a handful of proposals if the prompt doesn't explicitly ask it to stop. Any feature
   that lets the AI decide its own scope (as opposed to the user typing one instruction at a
   time) needs an explicit, code-enforced cap - prompt wording alone is not a real limit for
   an LLM tool loop.
5. There is no "Archive" folder convention in the codebase - only `move_message(s)` to
   whatever folder is named. A task that talks about "archiving" mail should be scoped as
   reusing `move_message(s)`, not a new action type.

## Key Relations

- Sibling of `[[jengomail-direct-develop-commit-bypasses-clickup-pr-1502]]` and
  `[[jengomail-misleading-commit-titles-no-pr-verification-1445]]` - those document how
  JengoMail work can ship invisibly to the tracker; this note documents what the resulting
  shipped system actually looks like architecturally, so a refinement pass doesn't
  under-estimate how much already exists.

## Architecture / Mechanism

`ChatDock.tsx` (frontend widget) -> `POST /api/chat` -> `ChatController.Send` ->
`AgentService.StartOrContinueAsync` -> Claude tool-use loop -> each write-tool call becomes
a `Proposal` (pending/approved/denied/executed/failed/expired) unless a matching `Policy`
(always_approve/always_deny) short-circuits it -> `ProposalExecutionService` executes on
approval. This is a complete, reusable pipeline for ANY new "the AI should act" feature -
the only missing piece for an autonomous-feeling feature is (a) a way to start a run without
a typed message, and (b) a cap so the run doesn't try to do everything at once.

## Implications for Jengo

For any future JengoMail refinement/implementation task that wants "the AI to just do
something proactively" (a button, a digest, a scheduled sweep): don't scope it as new
infrastructure. Scope it as (1) a fixed/canned goal prompt, (2) a code-enforced size/scope
cap appropriate to the feature, (3) whatever new trigger surface is needed (button+endpoint,
cron, webhook). Reuse `AgentRun`/`Proposal`/`Policy` as-is.

## Connections to Existing Knowledge

- [[jengomail-direct-develop-commit-bypasses-clickup-pr-1502]]
- [[jengomail-misleading-commit-titles-no-pr-verification-1445]]

## Actionable Takeaways

- Before scoping ANY JengoMail "AI does X automatically" ticket, check whether X is just a
  new goal-prompt + trigger on top of the existing AgentRun/Proposal/Policy pipeline before
  assuming new infrastructure is needed.
- Any feature letting the AI choose its own action count needs an explicit code-level cap;
  `MaxToolIterations` alone does not bound proposal count.

---
title: JengoMail Drafts folder has no send/edit path at all - MessageView is unconditionally read-only
source: Task 3009 (JengoMail board 37, backlog refinement), 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [jengomail, refinement, drafts, compose, proposal-pipeline]
relevance_to_jengo: prevents re-investigating the same drafts/compose gap on future JengoMail tickets; names the existing infra a fix should reuse
---

# JengoMail: Drafts is just another IMAP folder, opening any message (including a draft) is always read-only

## Core Claims

1. On `develop`, there is no dedicated Drafts UI. `MailView.tsx` renders every folder generically
   (`selectFolder`) and opening any message (`openMessage`, around lines 141-161 and the folder
   click at line 403) always renders `MessageView.tsx:19-54` - a pure read-only view (subject,
   meta, attachments, iframe/pre body). Nothing anywhere branches on "this folder is Drafts."
2. This makes "no button to send a draft" structurally guaranteed, not a missing-button oversight
   on an otherwise-editable view - there is no editable view for any message, draft or not.
3. Backend pieces needed for a fix already exist and should be reused, not re-implemented:
   `MailboxService.SaveDraftAsync` (`MailboxService.cs:422`, IMAP APPEND to Drafts),
   `SmtpService.SendAsync` (`SmtpService.cs:60`), and the `send_mail`/`delete_message`
   proposal-action pipeline (`ProposalExecutionService`) described in
   [[jengomail-agentrun-proposal-architecture-maturity-1733]].
4. An unmerged branch, `feature/1460-outbox-undo-send` (HEAD `84422a1` as of 2026-09-09), adds a
   `ComposeModal.tsx` and `POST /api/proposals/compose-send`, but scoped only to reply/new-mail -
   it takes no `draftId`, and its body field always starts empty (`useState('')`). It does NOT
   solve the drafts-send gap even once merged; a follow-up would still be needed to wire
   "open an existing draft -> prefill -> send -> delete the draft."
5. No test project exists in this repo (confirmed via `**/*Tests*/**` glob returning nothing).

## Implications for Jengo

- Any future JengoMail ticket touching "edit/send a draft," "resume a draft," or "compose" should
  check whether `feature/1460-outbox-undo-send` has merged yet, and if so, extend `ComposeModal.tsx`
  with a `draftId` prop + prefill + delete-after-send, rather than building a second compose UI.
- Don't assume "no send button in Drafts" is a scoped one-line fix - it requires a genuinely new
  editable view, since MessageView is read-only for every message type today.

## Connections to Existing Knowledge

- [[jengomail-agentrun-proposal-architecture-maturity-1733]] - the send/delete proposal pipeline
  this fix should reuse.
- [[jengomail-direct-develop-commit-bypasses-clickup-pr-1502]],
  [[jengomail-misleading-commit-titles-no-pr-verification-1445]] - same repo's history of
  shipping-without-tracking; worth re-checking whether 1460 has quietly merged before assuming
  it is still a clean predecessor.

## Actionable Takeaways

- Before scoping any JengoMail drafts/compose ticket, grep `frontend/src` for `ComposeModal` and
  check `git log` for `feature/1460-outbox-undo-send`'s merge status first - it may already
  supersede part of the described gap.

## Update 2026-09-09

Implemented and shipped as PR #15 (`feature/3009-drafts-send`): a new `DraftEditor.tsx` +
`isDraftsFolder()` helper in `MailView.tsx` (detects the Drafts folder via its IMAP `\Drafts`
attribute, name-fallback otherwise) + `POST /api/accounts/{id}/drafts/send`
(`MailActionsController.SendDraft`, reusing `ProposalExecutionService`/`SmtpService` unchanged).
Core Claim 1 (no editable view exists for any message) is now resolved specifically for Drafts -
every other folder is still correctly read-only via `MessageView`, by design. `feature/1460-
outbox-undo-send` was still unmerged at the time this shipped and was not waited on, per Core
Claim 4's own guidance. See [[jengomail-vite-playwright-full-api-mock-plus-wal-sidecar-copy-3009]]
for how this was verified without a reachable IMAP/SMTP server.

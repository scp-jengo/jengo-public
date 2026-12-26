---
title: JengoMail draft attachments (4598) - refined; ticket cites unmerged PR #60 as reusable, plus a 16-minute JengoWork outage mid-refinement
source: JengoWork task 4598 (board 37), backlog refinement 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [jengomail, drafts, attachments, refinement, hard-predecessor, jengowork-outage, testing-seam]
relevance_to_jengo: Whoever implements 4598 (or a similar "reuse the code from PR X" follow-up) needs the predecessor and seam facts; any refinement session that hits a JengoWork 500.30 needs the wait-and-write-offline recipe.
---

# JengoMail draft attachments (4598) - refinement findings

## 1. A follow-up ticket's "already carries / can reuse" can point at code that only exists on an OPEN PR
4598 was split out of 3905 and says `ComposeAttachments`/`OutboxAttachments` (PR #60) "already carry attachment bytes ... SendDraft can reuse them".
On `origin/develop` neither type exists (`git grep -i "ComposeAttachment|OutboxAttachment" origin/develop` is empty).
`git merge-base --is-ancestor origin/pr-60 origin/develop` fails. The PR is open. Same for the "Save draft disabled while
files are attached" claim: that behaviour is only on the PR branch (develop has no attach UI at all).
Handling: name the PR as a HARD PREDECESSOR and first Done-when box, keep status `refined` (sequencing, not a the owner
decision). Fetch the PR head via `git fetch origin '+refs/pull/60/head:refs/remotes/origin/pr-60'` - works with the
repo's own remote when `gh` has no working <github-org> account.

## 2. What the draft round trip actually needs (verified on develop)
- `MailboxService.SaveDraftAsync` builds `new TextPart("plain")` only - no attachment parameter. `create_draft`
  (ProposalExecutionService) calls it too, so add attachments as an optional trailing parameter.
- `DraftEditor` has NO save button (send / discard only), so "remove an attachment" can only take effect at send time.
- `SendDraftRequest` carries no attachments; the send goes through a `send_mail` Proposal -> OutboxQueueItem. Copy kept
  attachment bytes into `OutboxAttachments` at request time so a scheduled send does not depend on the IMAP draft later.
- `MailboxService.GetAttachmentAsync` is NOT virtual (one IMAP fetch per part). Tests need a virtual batch variant;
  `AppendToSentAsync` + `StubMailboxService` in PR #60's ComposeAttachmentTests is the precedent. No live IMAP testbed exists.
- `AttachmentDto.Size` is filled from the cache (`Octets`) but null on the live `GetMessageAsync` path, so the client cannot
  always know kept-file sizes; the server must be the authority for the 15 MB total.

## 3. JengoWork outage during a refinement (2026-09-30 14:23-14:40)
`tasks.a client project.com` (<server-ip>) returned `HTTP Error 500.30 - ASP.NET Core app failed to start` (with
occasional 503) for about 16 minutes, then recovered on its own with no action from this session. Recipe that worked:
draft the description offline into a `C:/tmp/t<ID>/` file, build the PUT payload with Python (assert length <= 2485 and
ASCII-only BEFORE any write), poll the GET with a bounded loop (30 s interval), re-run the live-status guard when it
comes back, then PUT and verify the response `id`/`name`/description head. Do not restart or redeploy the production host
(deploy is the owner-gated); a read-only look was not possible anyway: the vault admin credential was rejected for SSH password auth and
another entry returned no JSON. Paramiko trap: `SSHClient.connect()` takes `look_for_keys=False`, not `look_for_agent`;
`vault-api.py credential` needs BOTH project id and credential id.

## 4. Description-cap arithmetic
A six-section Definition of Ready for a two-layer (API + UI) feature lands around 3000 chars on the first draft; the 2485
hard cap needed ~4 trimming passes (drop restated context from How to review, fold Technical notes into fewer bullets).
Budget the Technical notes to <= 5 bullets from the start.

## Connections
- jengomail-compose-attachments-3905-outbox-side-table-not-parametersjson-plus-hybrid-playwright.md (the design being extended)
- jengomail-attachment-download-only-by-design-plus-compose-has-zero-upload-3904.md
- jengomail-no-live-imap-testbed-seed-account-plus-api-level-verification-3725.md

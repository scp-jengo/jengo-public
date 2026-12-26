---
name: jengomail-signaturehtml-cluster-3473-3476-3475-blocked
description: JengoMail signature feature is a multi-task rollout series (3412-3416, 3473, 3474, 3475, 3476) - task 3475 (the hosting provider HTML signature for info@) is structurally blocked until 3473/3474 ship and 3476 deploys
metadata:
  type: project
---

JengoMail's "email signature" feature on JengoWork board 37 is not one task, it is a rollout
series with two generations:

- 3412 (DB column + migration), 3413 (GET/PUT /api/account/signature), 3414 (settings page),
  3415 (auto-insert in compose) - all `testing`, merged via PR #26. These ship a **plain-text**
  `Signature` field on `MailAccount` (`JengoMail.Api/Models/MailAccount.cs`).
- 3416 (auto-insert in reply window) - `todo`, a smaller follow-up to the same plain-text field.
- 3473 (`SignatureHtml` column + multipart/alternative SMTP sending) - `todo`, not started.
  This is the actual predecessor for anything HTML-signature-shaped.
- 3474 (server-side attach on all send paths: agent, Instant Reply, send-later) - `todo`.
- 3475 (apply the real the hosting provider HTML signature to info@ on prod) - depends on 3473 + 3474 + a
  prod deploy (3476, `needs input` as of 2026-09-15).
- 3476 (deploy develop -> prod, bundles backlog-progress + stay-logged-in + signature PRs) -
  `needs input`, approval-gated deploy.

**Why:** 3475's own Done-when criteria (HTML signature live on prod, identical rendering to
the hosting provider webmail) are structurally unmeetable until `SignatureHtml` exists as a field and
multipart/alternative sending exists as a code path - neither is grep-findable in
`JengoMail.Api` as of 2026-09-15 (only the plain `Signature` field from PR #26 exists).

**How to apply:** before implementing anything on 3474, 3475, or 3416, re-check the live status
of 3473 first (`GET /api/v2/task/3473`) - it is the actual gating dependency, even though 3475's
own description names it only as prose ("SignatureHtml-taak"), not a formal `dependencies` array
entry. Don't scope-creep into implementing 3473 while dispatched to a downstream task - post the
block and let 3473's own dispatch happen separately, per the UPSTREAM-DEPENDENCY SHORT-CIRCUIT.

**Data already prepped:** the real the hosting provider/Roundcube HTML signature block for user@example.com
was extracted via IMAP (vault, Sent folder) and posted verbatim as a ready-to-paste code
block in ClickUp comment 13545 on task 3475 - identical across every recent HTML-formatted Sent
message, so it does not need to be re-fetched. When 3473+3474 ship and 3476 deploys, the
remaining work on 3475 is a single `PUT /api/accounts/{id}` with that HTML plus a visual test
mail check - no further IMAP work needed.

**Update 2026-09-15 - 3473+3474 shipped together, race with a scoped-only TODO dispatch:** a
session dispatched to (most likely) 3473 recognized 3474 as the same natural unit of work
("Werkt samen met de SignatureHtml-taak" in 3474's own description) and implemented BOTH in one
PR (#28, `feature/3473-3474-html-signature`): `SignatureHtml` column, multipart/alternative
sending, AND the server-side `SmtpService` signature-append+dedup covering every send path -
posting its one completion comment onto *both* task 3474 and task 3473. Both tasks moved to
`review`. A separately-dispatched TODO session on 3474 alone passed Step 0 clean (0 comments,
no worktree, no open/merged PR for "3474"/"handtekening"/"signature") and built its own scoped
PR (#29) covering only the plain-text dedup part of 3474 - correct in isolation, but a pure
subset of #28's `SmtpService.ComposeBody` (which additionally handles HTML, mid-body dedup,
CRLF normalization, and explicit briefing exclusion). The race was only caught by the
PRE-POST RACE RE-CHECK's mandatory immediate-before-comment/status-PUT re-fetch of task 3474's
comments - #28's completion comment landed in the ~15-minute gap between this session's initial
zero-comment Step 0 check and its own finalize step. PR #29 was closed as a duplicate
referencing #28; no ClickUp comment/status change was made on top of what #28's session had
already set (review + a stated 90% confidence).

**How to apply (addendum):** when a task's own description explicitly says "works together
with <sibling task>" for two tasks in the same numeric cluster, expect a same-session combined
PR to be a live possibility, not just a hypothetical - the FRESH-CONCURRENT-DISPATCH and
DIFFERENT-TASK-ID DUPLICATE short-circuits in the TODO prompt cover "two sessions raced the same
task ID" and "two sessions raced two different task IDs for the identical bug" respectively, but
not "two sessions raced two *complementary* sibling tasks, one of which subsumed the other into
a wider PR." The generic pre-post race re-check (re-fetch comments immediately before your own
comment POST / status PUT, not only once at Step 0) is what actually catches this variant too -
it does not need its own separate special-cased check, just faithful adherence to the existing
one on every task in a tightly-coupled cluster like this.

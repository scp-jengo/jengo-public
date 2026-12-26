---
title: Obsolete-status migrated task with named successor and continuing comments - trust the closure marker, verify forward, do not reopen
source: JengoWork task 447, 2026-08-16
type: pattern
date_integrated: 2026-08-16
tags: [jengowork, clickup-migration, review-flow, status-gate, obsolete, human-only, outbound-email-gate]
relevance_to_jengo: recurring shape for any migrated task whose description footer records an original ClickUp status of "obsolete" - tells the review flow how to read a comment thread that keeps going after an explicit closure note without mistaking later activity for a reopen.
---

# Obsolete-status migrated task with named successor - trust the closure marker

## Core Claims
1. A ClickUp->JengoWork migrated task's description footer ("oorspronkelijke status: obsolete") plus an early-dated comment that both re-confirms the closure reason AND names a successor task ("Vervolg in nieuwe taak: X") is a strong, cheap-to-verify signal that the task's own original deliverable is moot - even when the live JengoWork status reads `review` and later comments in the same thread describe substantial follow-on work.
2. Comments continuing chronologically AFTER an explicit closure note do not imply the closure was reversed. They can instead record work done *in service of the successor's own event*, still logged under the original task ID because that is where the context already lived (demo readiness verification, an email draft prepared for the superseded date). Read the closure note as authoritative; read the later comments as evidence for the successor, not as a reopen.
3. Verify the named successor by keyword search across the board's task list (`GET /list/{id}/task`, filter title/description for the cited keywords) rather than trusting the citation blind - this is the same "verify forward" discipline QA-charter-style no-PR tasks already use, applied here to a closure claim instead of a charter claim. Task 445 (a "give demo and record follow-up appointments" task) was found this way and confirmed the citation in comment 1750.
4. This task's own deliverable (send a personal, tone-checked demo email to an external contact) is additionally gated by the standing outbound-email rule - never auto-send client-facing email, draft only, human tone approval required - so even if the date had not passed, an agent could not have closed the loop by sending the email itself. Combined with the passed deadline (task called for action "voor 27 juli"; session ran 2026-08-16, three weeks past even the rescheduled 29-07 date), there was nothing agent-doable left regardless of the obsolete signal.

## Key Concepts
- **Closure-note-then-continuing-comments** - a migrated-thread shape where an "afgesloten als X" comment is followed by further comments that look like active work, because JengoWork/ClickUp comment migration preserves chronology but not the semantic fact that the task's *deliverable* was already superseded.
- **Named successor citation** - a comment that states a follow-up task's title/purpose in prose without a hard task-ID link (migration doesn't always carry cross-task links) - treat as a claim, confirm via board search before trusting.

## Key Relations
- This is a variant of the "review task where nothing agent-doable remains -> feedback" rule (JengoWork status gate) - the obsolete/successor signal is *why* nothing remains, not a separate mechanism.
- It also parallels the QA-CHARTER "verify forward" pattern (search the list for a task created after this one that names it) - same verification move, different trigger (a closure claim rather than a charter's stated test scope).

## Architecture / Mechanism
Detection sequence used: read task description for a migration footer citing "oorspronkelijke status: obsolete" -> read comments oldest-to-newest for an explicit closure note -> extract the named successor -> `GET /list/{listId}/task` and keyword-match the successor's title -> confirm it exists and is itself already at a late-stage status -> post one consolidating comment naming the successor and stating nothing agent-doable remains -> set status to `feedback` (ceiling; recommend a human close it as obsolete since that status isn't agent-settable here) rather than attempting the original ask.

## Implications for Jengo
- Don't let "the comment thread keeps discussing real, verifiable work" override an earlier explicit closure note from the same thread - check dates/order, and weigh the closure note as the controlling fact once its named successor is confirmed to exist.
- When a task's sole deliverable is sending a specific piece of outbound communication, the outbound-email/WhatsApp send gates apply regardless of how stale or resolved the surrounding facts are - never treat "well, the meeting doesn't matter anymore, may as well send it" as a reason to bypass the human-approval gate; the correct move is to say nothing needs sending, not to send it now.

## Connections to Existing Knowledge
- [[jengowork-testing-status-server-blocked-review-is-ceiling]] - same review->feedback ceiling this task used.
- [[clickup-to-jengowork-board-migration-playbook]] - general migration mechanics; this doc adds the specific obsolete-footer read.
- jengo-system-private CLAUDE.md "Jengo outbound email send gate" - the reason the draft in comment 1753 correctly stayed unsent rather than being sent by an agent even after confirming staleness.

## Actionable Takeaways
- On any migrated task with an "oorspronkelijke status: obsolete" footer, check for a closure-note comment naming a successor before doing any other review work - this is a 2-minute check that avoids reopening genuinely closed work.
- When the successor is confirmed, name it explicitly in the consolidating comment so a human scanning the task later doesn't have to re-derive the same citation-verification step.

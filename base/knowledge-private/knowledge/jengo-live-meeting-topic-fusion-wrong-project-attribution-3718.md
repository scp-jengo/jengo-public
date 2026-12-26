---
title: "jengo-live-meeting task 3718: extraction fused two unrelated topics into one ticket, attributing a different product's bug to NarokRide"
source: JengoWork task 3718 refinement (board 6, jengo-live-meeting), 2026-09-19
type: pattern
date_integrated: 2026-09-19
tags: [jengo-live-meeting, board-routing, task-extraction, refinement, a client-ride, provenance-verification]
relevance_to_jengo: extends the Django/Jengo name-gap pattern (task 3430) - the extraction pipeline can fuse two topics from the SAME transcript into one ticket, not just mistranscribe a name, silently pointing agent work at the wrong repo
---

# Task 3718: "NarokRide email/password reset broken" was extracted from an unrelated tangent

## Core Claims

1. Task 3718's title ("NarokRide (Maa Ride): fix email/password reset configuration - broken on
   the platform") was auto-filed from meeting-0RC8AB-2026-09-18. Reading the full transcript
   (`C:\meeting\transcripts\meeting-0RC8AB-2026-09-18.md`, lines 92-158) shows the actual
   password-reset remark ("The account, maybe it was Django, but now I don't know the password
   anymore... this also needs to be changed in Django mail") happened 15+ lines AFTER the owner
   finished talking about NarokRide and had moved on to an unrelated avatar-studio tool. "Django"
   here is the same Whisper mis-transcription of "Jengo" documented in task 3430 - and "Django
   mail" almost certainly means JengoMail (explicitly named as a product in flight at line 280 of
   the same transcript: "task manager, meeting client, Django mail"), not NarokRide.
2. The extraction LLM fused the nearby-but-unrelated NarokRide mention with the later
   password-reset tangent into one ticket, misattributing a probable JengoMail complaint to a
   completely different repo. This is a STRONGER failure mode than 3430's name-swap: 3430 got the
   right topic with a wrong name; this got the WRONG PROJECT entirely.
3. The task's own `.drafts.json` sibling file (generated 2026-09-18T20:09:43Z) does not contain
   this item at all - the password-reset conversation happened later in the meeting (21:45-21:47
   per transcript timestamps), so this ticket came from a later/incremental extraction pass not
   reflected in that snapshot. Don't assume a missing drafts.json entry means the ticket wasn't
   really extracted from that meeting - check transcript timestamps against the drafts.json
   `generatedAt` field before ruling a meeting out as the source.
4. Despite the misattribution, independent code investigation of the target project found a REAL, valid
   gap in its credential-recovery flow that plausibly matches the literal ticket title (the recovery
   path did not let a user actually reset their credential). The gap was self-documented in
   a code comment. This is unrelated to the meeting tangent but is
   still real, valuable, agent-fixable work.

## Resolution Used

Refined the ticket around the REAL, independently-confirmed NarokRide bug (not a guess at what
the meeting tangent meant) rather than bouncing to `needs input` - the found bug stands on its own
merit regardless of original intent, and a bare "this might be about the wrong project" diagnosis
without concrete alternative content would have cost a round-trip for a maybe. Documented the
provenance ambiguity explicitly in the description's Technical Notes AND in a separate
intent_confidence comment (scored 55%, reflecting genuine doubt about intent-match despite high
confidence in the spec's own technical correctness) so a human skimming the ticket sees the caveat
without it blocking refinement.

## Key Relations

- Extends [[jengo-live-meeting-django-jengo-name-gap-plus-item-fusion-3430]] - "item fusion" there
  was ONE spoken turn with two asks producing one garbled item; here two SEPARATE, non-adjacent
  topics (minutes apart, separated by an intervening subject change) got fused into one ticket.
  Same root pipeline weakness (`generateDraftItems()` / `DRAFT_EXTRACTION_SYSTEM_PROMPT`,
  `server.js:1286-1355`), different manifestation - worth widening 3430's own eventual fix (if any)
  to cover cross-topic fusion, not just same-turn multi-ask fusion.
- Sibling precedent: task 3597 on this same board ("Voltooi de Avatar Studio", VERVANGEN comment)
  shows this board's established pattern for a meeting-extracted item that turns out to target the
  wrong/too-vague scope: supersede with concrete, correctly-scoped work, don't just delete or leave
  it dangling.

## Reuse

Before refining ANY jengo-live-meeting-sourced ticket whose title names a specific project: find
the source meeting transcript (match by task's `date_created`, converted from ms epoch, against
`C:\meeting\transcripts\meeting-*-YYYY-MM-DD.md` filenames) and grep it for the ticket's own
keywords BEFORE trusting the title's project attribution - especially when the described bug
class (here: "email/password reset") doesn't actually exist in that project's real architecture
(NarokRide is phone+PIN, has no email login at all). A mismatch between the ticket's literal claim
and the target repo's real architecture is itself a strong signal to go read the transcript, not
just the repo.

---
title: JengoWork board 6 same-meeting sibling scope dedup, plus a dangling "move to real board, set obsolete" instruction
source: JengoWork task 875 (jengo-live-meeting board 6), refinement session 2026-08-28
type: pattern
date_integrated: 2026-08-28
tags: [clickup-refinement, jengowork, board6-meeting-agent, a client-platform, scope-dedup]
relevance_to_jengo: extends the existing board-6-is-a-triage-inbox finding (jengowork-agenda-item-trace-to-source-meeting-transcript-865.md) with a concrete scope-dedup technique for same-meeting clusters, and flags an incomplete migration step worth checking on future passes over this board.
---

## What happened

Task 875 ("a client collection page: full design review") traced back to meeting
`DK0ZO9-2026-08-28.md` (per the established board-6 triage-inbox pattern) and turned out to be
about a client Insights' Collection page — not jengo-live-meeting. Before drafting a spec,
`GET /list/6/task?include_closed=true` showed the SAME meeting had already spawned ~15 sibling
tasks (862-879 range), most already `refined`, each scoped to one narrow slice of the same
walkthrough: #864 double locale-prefixed URLs, #865 dead advanced-search control, #867
language-switching/translation fixes (explicitly listing "collection Browse/vehicle-count text"
in its own Done-when), #871 Search Register page stats/filters, #872 About page icon list, #874
extracting the shared "Ready to explore the a client Register" CTA component (also touches the
Collection page).

Two of task 875's three named symptoms (untranslated "Browse" button + "vehicles across N
types", and the duplicated register-CTA block layout) were **already fully covered** by #867 and
#874 respectively. Only the third symptom — hero buttons pill-shaped (`border-radius:100px`)
vs. the sitewide house-style button `.bdb-btn` (`border-radius:7px`) — was still unclaimed.
Refining 875 as if it were the whole "full design review" ask would have silently duplicated two
already-refined tickets' scope.

**Fix applied:** scoped 875's Done-when to just the unclaimed hero-button-radius fix + a general
layout-consistency pass, with an explicit Done-when line "Does not duplicate #867 ... or #874
..." and a Technical-notes cross-reference naming both sibling task numbers, so whoever
implements 875 doesn't re-touch ground already owned by a parallel ticket (both PRs will touch
the same two files, `page-collection.php` and `CollectionPage.tsx` — flagged as a merge-order
heads-up, not a hard predecessor, since neither ticket blocks the other's spec).

**Separate observation, not acted on:** #867 and #874 each carry a comment: "MOVED to the
a client Insights ClickUp board: <url> - please set this JengoWork task to 'obsolete'" — but both
are still sitting at `refined`, not `obsolete`, meaning that migration instruction was never
carried out. `obsolete` is not part of the documented human-owned-lane gate (only `done`/`closed`
are blocked per the current STATUS GATE), so an agent picking up either of those tasks next could
plausibly complete the instruction — but doing so wasn't part of task 875's own scope, so it was
left alone rather than acted on unprompted.

> **CORRECTION (same day, task 876):** the claim above — "`obsolete` is not part of the
> documented human-owned-lane gate" — is wrong, and was already disproven by a sibling session's
> real PUT test *before* this doc was even written (see `jengowork-863-duplicate-relocation-race-conflicting-canonical.md`
> claim #5, same date). Task 876 (a near-identical dangling "MOVED ... please set this to
> 'obsolete'" case, verified live against the real ClickUp task it named — genuinely relocated,
> not a stale/dead link) re-confirmed it: `PUT status: obsolete` on JengoWork returns the exact
> same blocked body as `done`/`closed` — `{"err":"agents cannot move or create tasks in 'done'
> lanes (done/closed are human-owned)"}`. Do not act on this doc's original "could plausibly
> complete the instruction" framing — an agent that tries will always be blocked. The correct
> resolution (used on both 863 and 876) is: attempt the PUT once to get the `err` on record if
> useful, then fall back to `needs input` with a comment naming the live duplicate and the block,
> and leave the actual `obsolete`/close-out to the owner.

## The pattern (generalizable)

When refining ANY task on a same-meeting cluster (board 6, or any other meeting-triage inbox):
1. List sibling tasks on the board filtered to a similar `date_created` (same meeting) before
   drafting a spec — not just a title/keyword sibling scan, since these tickets are extracted
   agenda items with no shared vocabulary by design.
2. Read each already-`refined` sibling's own Done-when list, not just its title — a sibling can
   explicitly absorb part of the current ticket's symptom list (as #867 did for 875's translation
   complaint) without that being obvious from the title alone.
3. If a symptom is already claimed elsewhere, narrow the current ticket's scope and name the
   claiming ticket explicitly in both Done-when (as an exclusion) and Technical notes (as
   context) — don't silently drop it (a future reader needs to know why it's missing) and don't
   duplicate it (wasted implementation cycle on both tickets).
4. If a sibling carries a dangling "move me / close me" instruction that's evidently unexecuted,
   note it but don't act on it unless it's the task you were actually dispatched to work — acting
   on an unrelated task outside your dispatch scope risks interfering with an in-progress human
   or agent workflow you don't have full visibility into.

## Reuse

Next time a board-6 (or similar triage-inbox) task's description reads like one slice of a
broader "we walked through the whole site and found N things" meeting, always pull the full
sibling list by board + rough creation-time window before drafting — the other N-1 slices are
very likely already filed, and several may already be `refined` with Done-when items that
directly overlap the current ticket's named symptoms.

See also: `knowledge/jengowork-agenda-item-trace-to-source-meeting-transcript-865.md` (the
original board-6-is-a-triage-inbox discovery), `knowledge/refinement-migrated-ticket-original-task-id-reveals-stale-existing-prs.md`
(a different but related "check siblings before drafting" discipline).

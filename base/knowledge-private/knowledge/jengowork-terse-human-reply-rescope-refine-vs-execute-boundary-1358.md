---
title: A terse human reply on a needs-input task is a valid re-scope trigger even without ticket-style framing; whether to refine-around it or execute it directly depends on whether the ask is mechanical
source: JengoWork task 1358 (a client project checklist PDF), 2026-09-07
type: pattern
date_integrated: 2026-09-07
tags: [jengowork, refinement, low-end-blind-spot, rescope, pdf]
relevance_to_jengo: Refines the intentional-re-scope-via-comment guard and the same-day non-code low-end-blind-spot doc with a third, same-day confirmation, plus a missing decision boundary between the two documented resolutions (refine-around vs. execute-directly).
---

# Terse human reply = valid re-scope; refine-around vs. execute depends on mechanicalness

## Core Claims

1. Task 1358 had already been refined, prepped (PR #147, a CSV checklist of 2448 rows verified
   against live staging), and moved to `needs input` pending the client contact. A single terse, un-framed
   human reply from the owner — "kun je hier een pdf van maken die ik naar de klant kan sturen, die
   checklist" (no "why", no proposed Done-when, not written as a ticket at all) — was enough to
   revert the task's status to `backlog` and re-enter the refinement queue. `[[clickup-intentional-rescope-via-comment-vs-accidental-requeue-869ekj972]]`'s discriminator ("an intentional
   re-scope has a comment that explicitly proposes new Done-when/How-to-test criteria") does not
   require that level of formality — a plain, casual, on-topic human ask is just as valid a trigger.
2. This is the THIRD same-day confirmation of "human/agent comment on a low-status task is an
   actionable re-scope, not re-queue noise" (869ekj972 same day pattern generally; task 589
   same-day non-code variant; this task). The pattern is now well-established, not a one-off.
3. NEW distinction the two prior docs don't make explicit: whether to (a) refine around the new
   scope and hand off via `refined` status, or (b) execute the ask directly in the same session,
   depends on whether the ask is **mechanical** (zero new decisions — task 589: print
   already-finished, already-approved HTML straight to PDF) vs. requires **new judgment calls**
   (this task: which of 2448 CSV rows across an *unmerged* PR branch to group/highlight, exact PDF
   layout — genuinely a small implementation task, not a one-step render). This session, dispatched
   strictly under a BACKLOG-refinement role (not a TODO/implementation role), refined around the
   new scope rather than building the PDF itself — consistent with the dispatch's own FOURTH-BRANCH
   instruction ("refine around the NEW scope ... then move to refined") and distinct from task 589
   where the ask had no real decisions left to make.

## Implications for Jengo

- Do not require re-scope comments to look like tickets before honoring them — a one-line casual
  human reply on a `needs input` task is sufficient, especially from the task's own requester.
- When such a comment surfaces mid-refinement-dispatch: if satisfying it is genuinely mechanical
  (no formatting/layout/grouping decisions, source data already finalized and merged), the 589
  precedent supports executing it directly in the same session. If it requires new judgment calls
  or the source lives on an unmerged branch, refine around it and let a TODO-dispatch session pick
  it up — do not stretch a BACKLOG-refinement dispatch into ad hoc implementation.

## Connections to Existing Knowledge

- `knowledge/clickup-intentional-rescope-via-comment-vs-accidental-requeue-869ekj972.md` — the
  original pattern; this extends its discriminator to informal, non-ticket-shaped comments.
- `knowledge/jengowork-backlog-legal-doc-human-comment-actionable-plus-headless-edge-pdf-589.md` —
  same-day sibling where the identical "human asks for a PDF in a comment" trigger was resolved by
  direct execution rather than refinement, because that ask was purely mechanical.

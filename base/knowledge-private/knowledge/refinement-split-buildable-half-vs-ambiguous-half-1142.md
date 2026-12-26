---
title: Refinement pattern - scope a two-part backlog item to its buildable half, name the ambiguous half in a comment instead of gating the whole ticket
source: JengoWork task 1142, Password Manager board (2026-09-01)
type: discovery
date_integrated: 2026-09-01
tags: [clickup-refinement, needs-input, scoping, passwordmanager]
relevance_to_jengo: recurring shape - a single vague backlog line bundles one concrete, buildable ask with one genuinely open, high-cost architecture decision
---

# Refinement - split a buildable ask from an ambiguous one instead of needs-input-ing the whole ticket

## Core Claims

1. Task 1142 read: "browser extension should be available for download in the app itself and it
   should also have a mobile app that is downloadable in the system itself." Two asks of very
   different size and certainty bundled into one line.
2. Investigation found: a real Manifest V3 extension already exists at `extension/` (webpack,
   never built/packaged/exposed anywhere) - a small, concrete, fully-buildable ask. But zero
   mobile app codebase exists anywhere in the project - "mobile app" could mean a PWA install of
   the existing React frontend (small) or a real native/cross-platform app (React
   Native/Flutter, a multi-week project needing new tooling and possibly app-store accounts).
   That's not an implementation detail, it's an architecture direction only the owner should pick.
3. The refinement skill's existing guidance (PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE) says: if
   Technical notes reveal an open decision blocking implementation, write the full DoR but move
   to `needs input` instead of `refined`. Applied literally to a two-part ticket, this blocks the
   ENTIRE ticket - including the half with zero open questions - behind an unrelated decision.
4. Resolution used: write the Problem/Solution/Done-when/How-to-test/How-to-review scoped ONLY to
   the buildable half (extension download), rewrite the title to match that narrower scope, move
   this task to `refined`. The mobile-app half was spun off as its own NEW task (1143) created
   directly at `needs input` with its own Problem/Solution naming the two candidate directions and
   their cost gap, cross-linked back to 1142 with one comment. This matches existing pitfall #188
   in the refinement skill exactly ("bundled either/or... split into two tickets... spin off the
   decision-requiring finding as a separate new task at needs input") - first-pass instinct was to
   only leave a comment on the original ticket naming the ambiguity, which would have gotten lost
   the moment the ticket's own title/description was rewritten away from "mobile app" entirely.
   Corrected before finishing the session, once #188 was re-read during the mandatory jengo-
   integration write-up.

## Key Relations

- This is the refinement-time mirror of the operational manual's Phase-5 "Split tickets" pattern
  (some asks agent-doable/PR-able, some human-only -> ship the doable ones, name the rest, don't
  gate on the human-only remainder). That pattern is documented for the REVIEW phase; this is the
  same principle one stage earlier, at BACKLOG->REFINED.
- Different from the HARD PREDECESSORS pattern (a chain of unbuilt sibling tickets is sequencing,
  not a the owner call, stay `refined`) - here the two asks aren't sequential, they're two
  independent deliverables of wildly different cost bundled under one backlog line.

## Implications for Jengo

When a backlog ticket bundles a concrete, buildable ask with a separate, genuinely open
architecture question with no existing code either way to lean on:
- Don't needs-input the whole ticket just because one part of it has an open question.
- Don't silently drop the ambiguous part either.
- Rewrite title+description to the buildable scope only, park the ambiguous ask in Technical
  notes + one comment naming the concrete choice needed (with a size/cost contrast for each
  option), and move to `refined`. The human decision then happens async without blocking real,
  ready work.

## Connections to Existing Knowledge

- Refinement skill pitfall #188 (bundled either/or bug report resolves to two different
  dispositions - split into two tickets, spin off the decision-requiring half as its own new
  `needs input` task) - this task is a second confirming instance of that exact pattern, just
  triggered by a two-part FEATURE request instead of a two-symptom BUG report.
- [[todo-task-own-dod-requires-pre-implementation-human-goahead]] - the general PRE-IMPLEMENTATION
  HUMAN GO-AHEAD GATE #188 (and this case) is a scoped exception to.
- Operational manual (`jengo-system-private/CLAUDE.md`) "Split tickets" section - the review-phase
  sibling of this same principle.

## Actionable Takeaways

- On any multi-part backlog line, check each part's buildability independently before deciding
  refined vs. needs-input for the ticket as a whole.
- A "no existing code at all + multiple plausible architectures with very different cost" signal
  (not just "no existing code") is the trigger for treating a sub-ask as its own open decision,
  distinct from ordinary missing-feature scope that a normal Solution/Done-when can just describe.
- When splitting, actually CREATE the second task (needs input, naming the specific choice) rather
  than only leaving a comment on the original - a comment on a ticket whose title/description got
  rewritten away from that topic is easy for a future scan to miss entirely.

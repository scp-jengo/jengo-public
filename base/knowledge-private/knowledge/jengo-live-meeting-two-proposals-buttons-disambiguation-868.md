---
title: jengo-live-meeting has two similarly-named "proposals" UI elements — refinement must disambiguate which one a task means
source: JengoWork task 868 refinement session, 2026-08-28
type: pattern
date_integrated: 2026-08-28
tags: [clickup-refinement, jengo-live-meeting, disambiguation, ui]
relevance_to_jengo: same failure class as task 852's cross-repo disambiguation, applied within a single file/repo
---

# jengo-live-meeting: two "proposals" UI elements, easy to conflate

## Core Claims

1. `public/index.html` has TWO distinct buttons that both relate to draft task proposals,
   and a vaguely-worded task ("make the proposals button blink/show a badge") can plausibly
   mean either one:
   - **In-meeting drafts button** (`#drafts-btn`, `onclick="openDraftsViewer(...)"`, ~line 814) —
     hidden by default, unhidden only when the CURRENT meeting ends, scoped to that one
     transcript's proposals. Disappears once the host leaves the meeting screen.
   - **Landing-page aggregate button** (`onclick="openProposalsViewer()"`, ~line 757,
     labelled "🗂️ Openstaande voorstellen") — persistent, shown on the home screen before
     joining any meeting, backed by `GET /api/proposals` which aggregates pending items
     across ALL meetings (`lib/drafts.js#aggregatePendingProposals()`, added by task 471).
2. The task's own wording ("proposals button", generic — not "drafts button") matches the
   landing-page element's function name (`openProposalsViewer`) more closely than the
   in-meeting one's (`openDraftsViewer`), and the landing-page button is also the one that
   actually needs a persistent attention signal — a host who closes the meeting tab and
   comes back later never sees the in-meeting button again, but will see the landing page.
3. Same disambiguation principle as `[[refinement-disambiguate-similar-features-via-board-list-name-852]]`
   (literal naming beats structural similarity) — just applied within one file instead of
   across repos. Both buttons "look like" a proposals feature; only a literal grep for the
   task's own vocabulary (`openProposalsViewer` vs `openDraftsViewer`) resolves which one a
   task actually targets.

## Implications for Jengo

- Before speccing any UI task on jengo-live-meeting that mentions "proposals" or "drafts",
  grep `public/index.html` for both `openProposalsViewer` and `openDraftsViewer` and check
  which one the task's context (host returns later vs. mid-meeting) actually implies —
  don't assume the first grep hit is the right element.
- The task's Technical Notes should name BOTH elements explicitly and state which one is
  in scope, so an implementer doesn't wire the feature to the wrong button (this was made
  explicit in task 868's refined description).

## Connections to Existing Knowledge

- [[refinement-disambiguate-similar-features-via-board-list-name-852]] — same principle,
  cross-repo instead of intra-file.
- [[jengo-live-meeting-deploy-drift-604]] — same repo; production is a manually-copied
  Scheduled Task, so a merged fix to either button isn't live until manually redeployed.

## Actionable Takeaways

- When refining a vague "the X button/page" ticket, grep the target file/repo for every
  function name matching the task's own noun before drafting Technical Notes, and name the
  disambiguation explicitly in the spec rather than leaving it for the implementer to guess.

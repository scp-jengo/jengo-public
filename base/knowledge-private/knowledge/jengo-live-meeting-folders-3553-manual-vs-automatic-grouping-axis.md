---
title: jengo-live-meeting task 3553 (Folders) - a "should this replace an existing grouping axis" fork resolved by manual-vs-automatic distinction, not bounced to needs input
source: task 3553 (JengoWork board 6, jengo-live-meeting), 2026-09-19, backlog refinement session
type: discovery
date_integrated: 2026-09-19
tags: [jengo-live-meeting, refinement-shortcut, decision-proposal, board-routing, data-model]
relevance_to_jengo: fifth board-6 refinement note from this same day's batch - extends the "resolve the fork yourself when it's additive and reversible" precedent from task 3554 to a genuinely different fork shape (three overlapping grouping mechanisms, not a scope/predecessor split)
---

# Task 3553: "Folders for meetings" named its own open design fork in the description - resolved without a needs-input round trip

## Core Claims

1. Task 3553 asked for Read AI-parity Folders (manual buckets: name, description, member
   list, report count, last-updated date) and explicitly flagged its own ambiguity: Jengo
   already groups meetings by Type (`meeting.template_id`, one per meeting, from
   `lib/templates.js`'s ten templates) and by Project (`topic`/`meeting_topic` tables,
   LLM-extracted per meeting, many per meeting) - a third grouping axis risks "three
   overlapping ways to group the same list."
2. Code investigation confirmed both existing axes are structurally *automatic*
   (classification/extraction, not user choice), while Read AI-style Folders are inherently
   *manual* (a person decides what goes in). That is a real, defensible distinction, not just
   a rationalization to avoid a needs-input bounce - the three mechanisms differ in kind, not
   just in degree.
3. The Meetings page filter bar itself already carries the confirming evidence:
   `public/index.html` ~L333 has a standing comment ("a 'Folder' or 'Source' filter with
   nothing behind it would be chrome pretending to be a feature") that predates this ticket
   and explicitly deferred building the Folder filter until a real folder model existed -
   i.e. this ticket's own target codebase already anticipated Folders as a distinct,
   additive concept, not a replacement.
4. Resolution: wrote the "sit alongside, not replace" answer directly into Technical notes
   with the reasoning, explicitly scoped consolidation of Type/Project/Folder as a *separate,
   later* UX call contingent on real usage data - and moved straight to `refined`, no
   `needs input` round trip. This mirrors task 3554's OUT-OF-SCOPE handling of its own
   deferred bullet (c) on the same day, not the genuine-fork-needs-the owner cases (3721/3722).

## Key Relations

- Sibling of [[jengo-live-meeting-calendar-toggles-3554-scope-split-hard-predecessor-vs-policy-reversal]]:
  both are 2026-09-19 board-6 refinements where the task's OWN description named an
  apparent fork, and both resolved it in-session by classifying the fork's true shape
  (predecessor vs. policy-reversal in 3554; automatic vs. manual mechanism here) rather than
  reflexively treating "the ticket itself raises a question" as proof a the owner decision is
  required.
- Contrasts with [[jengo-live-meeting-board6-maendeleo-3721-client-population-fork]] and
  [[jengo-live-meeting-board6-maendeleo-3722-needs-input-zero-footprint]] (same day, same
  board): those forks were genuinely unresolvable from the codebase alone (a word with two
  real-world referents; an initiative with zero footprint anywhere) and correctly went to
  `needs input` with a Decision proposal. The dividing line stays the same one documented for
  1573/3554: does implementation genuinely require the owner's confirmation before it can
  start? Here, "sit alongside" is the safe, reversible, purely-additive default that needs no
  sign-off; ripping out or merging an existing axis would have been the version that did.

## Implications for Jengo

- When a backlog ticket's own description raises "should this replace X or Y", check first
  whether the new mechanism and the existing ones differ in *kind* (e.g. manual curation vs.
  automatic classification/extraction) before assuming it's a genuine product-judgment fork.
  A structural difference is investigable and resolvable from the code; a preference between
  two structurally-equivalent options usually is not.
- `jengo-live-meeting`'s data model, as of 2026-09-19: `meeting.template_id` (Type, 1:1,
  automatic), `topic`/`meeting_topic` (Project, N:1 per meeting, automatic/LLM), and now
  `folder`/`meeting_folder` (spec'd, N:1 per meeting, manual) are three genuinely distinct
  grouping mechanisms by this test - worth knowing before any future ticket proposes a
  fourth.
- The existing `/api/notes` CRUD (`server.js` ~L2742-2813, tenant-scoped via `tenantOf(req)`,
  cross-tenant reads as 404 not 403) is this repo's reusable template for any future
  small-resource CRUD feature, not just Folders.

## Implementation session (2026-09-24, PR <github-org>/jengo-live-meeting#52, moved to review at implementation_confidence 85)

What the refinement's "model on /api/notes" guidance turned into, and what only showed up while building it:

- **Shape that worked:** `folder` (tenant column, like `note`) + `meeting_folder` (no tenant of its own -
  every write first checks BOTH the folder and the meeting against the caller's tenant, every read joins
  through both). `:meetingId` in the spec became the meeting ROW id, exposed as `id` (plus `folderIds`) on
  `/api/past-meetings` - the list never returned row ids before, only filenames.
- **Test the boundary at HTTP level, not only in SQL.** `test/tenant.test.js` proves the data layer; the
  REST layer needs two different tenants, and there is no IAM here. Boot the real server with
  `IAM_ISSUER` (any fake URL) + a known `SESSION_SECRET`, seed transcripts WITH `tenant:` front matter into a
  temp `JENGO_TRANSCRIPTS_DIR`, and forge the `jm_session` cookie (HMAC-SHA256 of the base64url payload,
  `tenantId` in it). Cross-tenant everything answered 404. Mutation-check it: dropping the meeting tenant
  guard failed exactly the two isolation tests.
- **UI gotcha: a popover that closes on `scroll` (capture) also closes when ITS OWN list scrolls, and one
  that closes on `resize` closes when a phone's keyboard opens for its text field.** Found only because a
  390px Playwright run timed out clicking "Create" ("element was detached"). Ignore scroll events whose target
  is inside the popover, and re-place on resize instead of closing. Regression e2e: 16 folders, scroll the
  picker, still visible; a mutation making the handler close on any scroll fails it.
- **Do not re-render the whole meetings list while a popover anchored to a row is open** - the next click
  lands on a row that was just replaced and is swallowed. Refresh only the one row's chips in place.
- **A button inside `<a class="meeting-row">` is invalid HTML.** Keep the anchor (its `href` is the deep link
  and `tests/meeting-identity.spec.js` selects `a.meeting-row[href=...]`) and put the button in a wrapper as
  its sibling; the anchor reserves right padding for it.
- **New public JS files must be added to `deploy_update.py` FILES** - `test/deploy-manifest.test.js` fails
  otherwise (it did its job here: `public/js/folders.js`).
- **Evidence attach on JengoWork:** `POST <internal-url>`
  (multipart field `file`) works with the NUMERIC v2 task id, not the URL slug `jxxc6z5aFB`; `GET` on the
  same path lists what landed. Both screenshots returned 200 and listed back.
- Harness facts (Windows Playwright EPERM, iam-only libuv crash, develop-not-master, <ci-account> token) were
  already in [[jengo-live-meeting-windows-host-test-harness-quirks-and-fake-upstream-preload-3554]]; the
  Playwright config problem is JengoWork task 4038 and was NOT touched here. Note `export GH_TOKEN=...` does
  not survive between separate Bash tool calls - source a tiny env file in each call.
- Judgment calls beyond the spec, flagged in the PR: folder names unique per workspace (case-insensitive,
  409); the Folder filter stays hidden until the first folder exists; API keys cannot read `/api/folders`.

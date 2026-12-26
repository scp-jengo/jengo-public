---
title: TaskManager task 1135 is the first ticket asking to structurally fix the 3-surface parity gap, not just hit it again
source: JengoWork task 1135 refinement (board 3), 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [taskmanager, jengowork, frontend, ui-parity, refinement, missing-mockup]
relevance_to_jengo: closes the loop on a 4-instance-documented recurring gap with the actual
  structural fix ticket, and extends the missing-design-reference pattern from visual-polish
  tickets to a structural-refactor ticket
---

# Task 1135: unify TaskEditor/BatchReview instead of porting one more feature between them

## Core Claim

Four prior knowledge docs (`jengowork-board1-mixes-jengoagi-meta-and-taskmanager-ui-tickets-task469.md`,
`taskmanager-batchreview-missing-copylink-1001-confirms-parity-gap-pattern.md`,
`taskmanager-link-clickability-accidental-default-plus-comment-render-gap-1033.md`, and the
`taskmanager-fullscreen-task-editor-lane-scoped-not-batch.md` design note) documented the same
recurring failure: `BoardView`/`Lane`, `TaskEditor.tsx`, and `BatchReview.tsx` are three
independently hand-rolled "view one task" surfaces in `C:\projects\taskmanager`
(`<github-org>/taskmanager`) with no shared component, so every feature/fix added to one needs a
manual second port to the others and that port keeps getting missed. Task 1135 is the first
ticket that asks to fix this AT THE ROOT — extract a shared task-detail component — rather than
being yet another instance of the gap surfacing on a new feature. As of 2026-09-01,
`TaskEditor.tsx` (508 lines) is the fuller surface (Tiptap `MarkdownEditor`, attachments,
Comments/History/Active tabs, story points/value/effort); `BatchReview.tsx` (259 lines) is
thinner (plain `<textarea>` description, no attachments panel, no activity/history tabs) but
owns batch-specific chrome (presence banners, quick-transition buttons, batch progress header,
"batch complete" pane) that must NOT be absorbed into the shared piece.

## Second finding: missing-mockup pattern applies beyond visual-polish tickets

The ticket title says "according to the mockup" but the task had zero attachments and no mockup
reference exists anywhere in the repo or elsewhere on the board. The prior missing-design-doc
precedent (`refinement-missing-design-reference-attachment-is-a-predecessor-not-needs-input-869eqp21q.md`)
was established on a visual-polish ticket. This confirms the same treatment applies to a
structural-refactor ticket too: name the missing mockup as the FIRST Done-when checkbox
("Mockup image attached to this task ... not yet attached") and stay `refined` rather than
routing to `needs input` — the component-consolidation work itself is fully specifiable and
buildable without the mockup; only pixel-level layout matching needs it.

## Implications for Jengo

- When task 1135 (or a TODO-dispatch on it) is picked up: extract the shared detail body into a
  new `TaskDetailPanel.tsx` (or similar) that both `TaskEditor.tsx` and `BatchReview.tsx` import,
  wiring `BatchReview`'s existing `detail`/`comments`/`users`/`lanes` state through it rather than
  rebuilding state management. Do not fold BatchReview's presence-banner/quick-transition/batch-
  progress markup into the shared piece — that's the batch-specific chrome each screen keeps.
- If future prompt/skill improvement is considered for the "missing mockup" case: it already
  generalizes correctly across both a cosmetic ticket and a structural one, no skill change
  needed this time.
- Once this ships, the four prior "surface X missed feature Y" docs above become historical —
  re-check them before citing as still-live gaps on any post-1135 TaskManager UI ticket.

## Connections to Existing Knowledge

- `taskmanager-batchreview-missing-copylink-1001-confirms-parity-gap-pattern.md`
- `taskmanager-link-clickability-accidental-default-plus-comment-render-gap-1033.md`
- `taskmanager-fullscreen-task-editor-lane-scoped-not-batch.md`
- `refinement-missing-design-reference-attachment-is-a-predecessor-not-needs-input-869eqp21q.md`

## Outcome (refinement, this session)

Refined with Problem/Solution/Done-when/How-to-test/How-to-review/Technical notes naming the
exact extraction (shared `TaskDetailPanel.tsx`, BatchReview keeps its own chrome, mockup named
as first Done-when checkbox). Moved to `refined` — no open the owner-level decision; the missing
mockup is a nameable predecessor, not an ambiguity requiring `needs input`.

## Outcome (TODO implementation, same day, PR #36)

Shipped as predicted: `TaskDetailPanel.tsx` owns title/priority/due-date/description
(`MarkdownEditor`)/assignees/attachments/Comments-History-Active tabs, fetching its own
comments/attachments/activity internally keyed on an `itemId` prop (plus an optional
`refreshToken` prop callers bump after their own Save, so an externally-triggered "edited"
activity row shows up without remounting the panel). `TaskEditor`/`BatchReview` each shrank
to their own chrome + a single `<TaskDetailPanel .../>` call; BatchReview gained attachments +
History/Active tabs it never had. Verified live via Playwright (dev-bypass instance): both
screens render/exercise every shared field with zero console errors.

The four prior "surface X missed feature Y" docs this doc's Core Claim named
(`jengowork-board1-mixes-jengoagi-meta-and-taskmanager-ui-tickets-task469.md`,
`taskmanager-batchreview-missing-copylink-1001-confirms-parity-gap-pattern.md`,
`taskmanager-link-clickability-accidental-default-plus-comment-render-gap-1033.md`,
`taskmanager-fullscreen-task-editor-lane-scoped-not-batch.md`) are now historical — a future
feature/fix touching the shared fields only needs one edit to `TaskDetailPanel.tsx`, not a
manual second port. Still open: PR #36 is unreviewed as of this writing, and the mockup gap
named above was never resolved (no mockup ever got attached), so field ordering/spacing in
the shipped panel reflects reasonable judgment, not a verified visual reference — a reviewer
correcting layout post-merge would not be surprising.

Unrelated but notable: mid-implementation, this task's PR ended up stacked on PR #34 (task
1033, same repo) because both touched `BatchReview.tsx`'s description field and comment
rendering — see [[stacked-pr-base-squash-merged-mid-session-rebase-onto-recovery-1135]] for
what happened when #34 merged (squashed) out from under this branch mid-session and how it
was recovered.

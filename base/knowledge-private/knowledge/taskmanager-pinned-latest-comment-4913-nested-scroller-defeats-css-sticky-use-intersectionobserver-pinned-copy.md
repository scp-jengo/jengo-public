# TaskManager 4913 - pin newest comment to screen bottom: refined to `refined`, nested scroller rules out CSS sticky

**Task:** JengoWork 4913 (board 3, TaskManager), refined 2026-10-05. Ask: the newest comment always visible at the bottom of the task details screen, slightly bigger font, fixed height; it stops being pinned once the user scrolls to it in the Comments list. Value 8 / effort 5 / risk 15 / intent_confidence 66.

## Core finding
The obvious fix (`position: sticky; bottom: 0` on the last comment `<li>`) cannot work in this layout. In `TaskDetailPanel.tsx` the comments live in `.comment-list`, which is its OWN scroller (`max-height: 220px; overflow-y: auto`, auto-scrolled to the bottom since task 1000). A sticky element resolves against its NEAREST scrolling ancestor, so it would stick inside that 220px box, never to the screen. A second limit: sticky is also confined to its containing block (the `<ul>`), so when the list is below the viewport the pinned item stays below the viewport too.

## Design chosen (spec only, not yet built)
- Render a SEPARATE pinned copy of the newest comment (read-only `MarkdownEditor`) in a bottom wrapper shared with the existing sticky Save/Delete bar (task 3655), not hard-coding that bar's height.
- Toggle it with an `IntersectionObserver` on the real last `<li>`, rooted at the host scroller (`.task-editor-detail` fullscreen view, `.batch-body` Batch Review). IntersectionObserver intersects through nested overflow clips, so a comment clipped by the list's own scroll counts as not visible and the pin stays on.
- The pinned copy must not change the scrollable height when it appears/disappears (else scroll-jump feedback loop), and must never hide the comment composer's Post button at max scroll.
- Neither jsdom nor the codebase has IntersectionObserver (grep: zero hits in `frontend/src`): unit tests need a stub and the component a guard; real proof needs Playwright at desktop + ~390px width.

## Judgment calls I made (flagged in the ticket comment, not asked of the owner)
Pinned also on the History/Active tabs; click-to-jump for clipped long comments (my addition); font size and fixed height are the implementer's pick. Left at `refined` because none is a the owner-only decision.

## Process notes
- Local `C:\projects\taskmanager` was on `main`, 224 commits behind `origin/develop` - read everything via `git show origin/develop:<path>` (see `taskmanager-base-repo-checkout-on-main-gives-stale-file-reads-3655.md`).
- Duplicate scan (changelog, branch names, 143 board tasks across 2 pages) found nothing open; closest finished work: 2978/3655 (sticky header + Save bar), 1000 (comment autoscroll).
- Description first draft was 2682 chars vs the 2485 cap; trimmed wording, no criterion dropped. A build script missing `import sys` failed BEFORE the `&&`-chained POST, so no half-written comment went out - keep chaining on exit codes.

## Connections
- `taskmanager-stale-modal-technical-note-sticky-works-across-shared-scroll-contexts-2978.md` - sticky works across the shared host scrollers for TOP-level elements; this note is the nested-scroller counter-case.
- `taskmanager-sticky-header-pins-at-scroller-content-edge-padding-gap-plus-vitest-empties-css-raw-3655.md` - the header/Save-bar sticky work this feature must stack with.

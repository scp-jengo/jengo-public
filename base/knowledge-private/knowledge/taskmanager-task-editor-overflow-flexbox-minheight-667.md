---
title: TaskManager task editor invisible overflow — flex min-height:auto edge case
source: JengoWork task 667 (taskmanager repo, board 3)
type: pattern
date_integrated: 2026-08-26
tags: [css, flexbox, overflow, taskmanager, playwright, verification-technique]
relevance_to_jengo: recurring class of bug (content silently clipped, not scrollable) plus a reusable before/after verification technique for headless sessions with no interactive browser
---

# TaskManager task editor invisible overflow — flex min-height:auto edge case

## Core Claims

1. A flex item with no `overflow`/`min-height: 0` of its own, nested inside an ancestor
   chain that DOES have `overflow: hidden` at every other level, silently grows to its
   content's full height and gets clipped by that ancestor with **no scrollbar exposed
   anywhere** — even when a descendant several levels deeper already has a correct
   `overflow: auto` rule.
2. This is invisible in code review: every relevant class in the chain except the one
   missing item *looks* correctly bounded (`.app-body`, `.main-pane`, `.task-editor-body`
   all had `overflow: hidden`; `.task-editor-detail`/`.task-editor-lanelist` both already
   had their own `overflow: auto`/`overflow-y: auto`). Only `.task-editor-overlay` — the
   direct flex-column child sitting between the correctly-capped ancestor and the
   correctly-scrollable descendants — was missing it.
3. The bug only manifests when content is tall enough to exceed the viewport (a long
   description + several comments + attachments — task 477's Comments/History/Active
   tabs, merged 2026-08-22, made this visible for the first time on tasks that previously
   fit) — so it can ship invisibly for a long time on typical seed/demo data.

## Key Concepts

- **Flex automatic minimum size**: by spec, a flex item's default `min-height` is `auto`,
  which resolves to the item's content min-content size unless `overflow` is something
  other than `visible`. Setting `overflow: hidden` (or `min-height: 0` explicitly) makes
  the item shrink to its flex-computed size instead of growing to fit content.
- **Silent clipping vs. scrolling**: an ancestor's `overflow: hidden` clips overflowing
  content with no way to reach it. An `overflow: auto` further down only helps if ITS OWN
  box is height-constrained — if an intermediate ancestor lets content dictate its size,
  the deeper `overflow: auto` never gets a bounded box to scroll within.

## Architecture / Mechanism

DOM chain for TaskManager's task editor (`frontend/src/App.tsx` → `BoardView.tsx` →
`TaskEditor.tsx`):
```
#root/.app (height:100%)
  .app-body (flex:1, overflow:hidden)      <- correctly capped
    .main-pane (flex:1, overflow:hidden)   <- correctly capped
      .task-editor-overlay (flex:1, NO overflow set)   <- THE GAP
        .task-editor-header (flex-shrink:0, fixed height)
        .task-editor-body (flex:1, overflow:hidden)    <- correctly capped, but only
                                                            matters if its own parent is
          .task-editor-lanelist (overflow-y:auto)      <- never got a bounded box
          .task-editor-detail (overflow:auto)          <- never got a bounded box
```

Fix: `.task-editor-overlay { overflow: hidden; min-height: 0; }` — one line, matches the
pattern already used one level up (`.main-pane`) and one level down (`.task-editor-body`).

## Verification Technique (reusable for headless sessions)

Real Playwright (`python -c "import playwright"` — usually pre-installed on this host,
see `headless-orchestration-no-browser-mcp-transient-playwright-install.md`) against a
`dotnet run` dev-bypass backend (`Auth:DevUser` in `appsettings.Development.json`) on an
isolated port, with the fix's own build serving `wwwroot/`. To prove a "content silently
overflows, not scrollable" fix definitively (not just "it builds"):

1. Build+run with the fix, create real test data via the app's own API (long description,
   several comments, a few attachments), set viewport to the reported short size
   (1366×768), and read `getBoundingClientRect().height` vs `scrollHeight` on the
   suspect overlay element — equal means correctly capped, unequal means still growing.
2. Set `.scrollTop = .scrollHeight` on the scrollable pane and re-check whether the
   Save/Delete button's `bounding_box()` Y-coordinate now falls within the viewport.
3. **Then temporarily revert just the CSS fix** (`git show HEAD~1:<path> > <file>`,
   rebuild, re-run the exact same script against the SAME seeded task/board — no need to
   recreate data), and capture the same measurements. This produces a genuine before/after
   pair (not just "after looks right") — in this case: before, the overlay was 1082px tall
   in a 768px viewport with the Save button sitting at y=1082 (362px off-screen) and BOTH
   `el.scrollTop = el.scrollHeight` AND a 5000px `mouse.wheel()` scroll had zero effect;
   after, the overlay was capped to exactly 720px (768 − 48px header) with a working
   internal scrollbar.
4. Restore the fixed file and rebuild before finishing — never leave the worktree sitting
   on the reverted version.

## Connections to Existing Knowledge

- Sibling entry to the many `headless-verify-*` patterns in `jengo-system-private/CLAUDE.md`
  for this exact repo (taskmanager/JengoWork) — same isolated-dev-bypass-backend +
  transient-Playwright approach, applied here specifically to an invisible-overflow class
  of bug rather than an auth/contract/role-gate check.
- See also `taskmanager-swimlane-ai-lane-coloring-668-refined.md` / task 668 — the PR
  immediately preceding this one in the same repo.

## Actionable Takeaways

- When a task names a specific ~768px window height and "content runs off with no way to
  scroll", suspect a flex `min-height: auto` gap before assuming a full layout rewrite —
  grep every ancestor in the chain for `overflow`/`min-height` and find the ONE level
  that's missing it relative to its siblings.
- The before/after temporarily-revert-and-rebuild technique above is worth reaching for
  whenever a fix's evidence would otherwise just be "after looks correct" — it's cheap
  (one extra build cycle) and produces much stronger proof, plus a literal screenshot pair
  a human reviewer can sanity-check without re-deriving the CSS reasoning themselves.

## Addendum (2026-09-04, task 1135) — the exact same gap recurred in a sibling `-overlay` class, undetected until a live testing-failed report

This fix was never generalized into a rule, only applied to the one class it was reported
on (`.task-editor-overlay`). When `BatchReview.tsx` grew its own fullscreen wrapper
(`.batch-overlay`, same DOM position in the tree: `.app-body` → `.main-pane` →
`.batch-overlay` → `.batch-header` + `.batch-body`), nobody checked it against this
doc's own fix — `.batch-overlay` shipped with `flex: 1; background: ...; display: flex;
flex-direction: column;` and no `overflow`/`min-height` at all, identical to
`.task-editor-overlay`'s pre-fix state. It sat live for weeks until task 1135's testing
round hit real tall content (a long description) and the owner reported "no vertical
scrollbar so i can see the whole task" — the identical symptom, a different class name.

Confirmed via the same before/after Playwright technique this doc documents: before the
fix, `.batch-overlay` grew to 1534px in a 700px viewport (`.batch-body`'s own
`clientHeight == scrollHeight == 1486`, `scrollTop` stuck at 0); after adding the same
`min-height: 0; overflow: hidden;` line, `.batch-overlay` capped to 652px and
`.batch-body` scrolled correctly (`scrollTop` 0→882). Shipped as PR #53.

**Generalized takeaway:** in this codebase, any new fullscreen `flex: 1; display: flex;
flex-direction: column;` wrapper mounted as a direct child of `.main-pane` (a "screen"
component — task editor, batch review, and any future one) needs `min-height: 0;
overflow: hidden;` on that wrapper itself, not just on its scrollable inner pane. This
is a class-level rule now, not a per-component fix: when adding or reviewing ANY new
`.xxx-overlay`-shaped component in `frontend/src/App.css`, diff it against
`.task-editor-overlay`'s three properties before shipping, rather than waiting for a
live testing-failed report to catch a missing one.

## Separate finding from the same session (not part of this fix)

Task 668's merged PR #13 landed on `develop`, but this repo's build-agent
(`C:\buildagents\taskmanager\scripts\server\build-agent.py`) deploys from `origin/main`
only — `develop` was 20 commits behind `main` and diverging, not a real integration
branch. Task 668's swimlane-color fix was therefore merged-but-never-deployed. Flagged as
a comment on task 668 rather than fixed here (out of scope for 667's PR). Worth checking
`git rev-list --left-right --count origin/main...origin/develop` on this repo before
picking a base branch for any future taskmanager task — `develop` existing does not mean
it's the branch that matters.

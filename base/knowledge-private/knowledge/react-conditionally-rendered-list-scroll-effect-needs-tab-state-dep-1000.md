---
title: Auto-scroll effect on a conditionally-rendered list must depend on the tab/visibility state too, not just the data
source: JengoWork task 1000 (taskmanager repo, TaskEditor.tsx comment auto-scroll)
type: pattern
date_integrated: 2026-08-30
tags: [react, useeffect, ref, taskmanager]
relevance_to_jengo: recurring UI pattern in TaskEditor.tsx/BatchReview.tsx and likely other tabbed detail panes across jengo's own tools
---

# Auto-scroll effect on a conditionally-rendered list needs the tab-state dependency too

## Core Claims
1. A `useEffect` that scrolls a list ref to the bottom, keyed only on the data array
   (`[comments]`), covers "load" and "data changed" but silently misses "the DOM node
   was unmounted and remounted while the data didn't change."
2. In a tabbed detail view (`activityTab === 'comments' && <ul ref={...}>...`), switching
   away to another tab unmounts the `<ul>` (ref becomes null); switching back mounts a
   fresh node. The comments array itself never changes across that switch, so an effect
   keyed only on `[comments]` never re-fires and the freshly-mounted list is left
   scrolled to its default (top) position.
3. Fix: add the tab-state variable to the effect's dependency array
   (`[comments, activityTab]`), guarded by a null check on the ref. This makes the
   effect re-run exactly when the node (re)mounts, in addition to when the data changes.

## Implications for Jengo
Any "scroll list to bottom/position X on load" requirement inside a component that
conditionally renders that list behind a tab/toggle needs its dependency array audited
for the toggle state, not just the underlying data — a plain code read of "does this
effect depend on the data that changes" misses the remount case entirely, and it will
pass 3 of 4 manual test criteria while silently failing the 4th (tab-away-and-back).

## Connections to Existing Knowledge
Same file/pattern family as `taskmanager-fullscreen-task-editor-lane-scoped-not-batch.md`
and the task-editor overflow fix (task 667, PR #14) — `TaskEditor.tsx`'s `.comment-list`
is shared markup between the Comments/History/Active tabs.

## Actionable Takeaways
When reviewing or writing a scroll-to-position effect anywhere in a tabbed/conditionally
rendered pane, check whether the scrolled element unmounts on tab switch — if so, the
tab/visibility state belongs in the effect's dependency array alongside the data.

---
title: A mobile drill-down layout can hide an action that has no precondition to reach it
type: pattern
---

# A mobile drill-down layout can hide an action that has no precondition to reach it

A responsive change converted a three-pane desktop mail layout (sidebar, list, reading pane, all visible) into a mobile drill-down gated by a `mobilePane` state with `display: none` on inactive panes. The "new message" button lived inside the reading pane, shown only when no message is open. On mobile that pane is only visible after opening an existing message, so the one action with no precondition ("start something new") became unreachable at 375px, although the button was in the DOM.

Review check for any "collapse N panes into a mobile single-pane flow" change: for every action inside each pane, ask whether reaching that pane's mobile-visible state has a precondition the action itself does not satisfy. Grep every setter of the drill-down state and confirm at least one path reaches the host pane without the precondition. Create/add/start-new actions inside a pane gated by "an item is already selected" are the tell.

An overflow-only sweep (scrollWidth vs clientWidth per view) cannot catch this class: it only proves what is rendered does not overflow, not that every action stays reachable. A live DOM visibility check plus a grep of the state setters is cheaper and more definitive than screenshotting navigation sequences.

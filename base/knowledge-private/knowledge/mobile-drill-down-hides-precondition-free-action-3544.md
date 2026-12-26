# Mobile drill-down CSS can hide an action that has no precondition to reach it

Task 3544 (JengoMail, PR #36): a responsive-CSS PR converted a 3-pane desktop Mail layout
(sidebar / message-list / reading-pane, all three always visible via CSS grid) into a
mobile drill-down, gated by a `mobilePane: 'sidebar' | 'list' | 'reading'` state and CSS
that does `display: none` on panes not matching the active one.

The "Nieuw bericht" (compose new email) button lives inside `.reading-pane`, rendered only
when `!message` (i.e. reading-pane visible, no message open). On desktop this is harmless
because the reading-pane is always on screen. On mobile, `.reading-pane` is now hidden
unless `mobilePane === 'reading'` - and the ONLY code path that sets `mobilePane` to
`'reading'` is `openMessage(uid)`, which requires an existing message's UID. Compose has no
precondition (it's explicitly the "start something new" action) but got placed inside a pane
whose mobile visibility is now gated behind "you already opened something old" - a
precondition it structurally cannot satisfy. Result: compose is completely unreachable on
mobile/tablet, confirmed live (button present in DOM, `is_visible() === false` at 375px).

**Generalizable check:** when reviewing any "convert N always-visible panes into a
mobile drill-down keyed by which pane is active" diff, for every UI action that lived
inside one of the panes, ask "does reaching this pane's mobile-visible state have a
precondition the action itself doesn't satisfy?" A zero-precondition action (create new,
add new, start new) sitting inside a pane whose visibility is gated by "an item is already
selected/open" is the tell - grep every setter of the drill-down state variable and confirm
at least one path reaches the action's host pane WITHOUT the precondition the action itself
doesn't need. An overflow-only Playwright sweep (scrollWidth/clientWidth per view) cannot
catch this class of bug at all - it only checks that whatever IS rendered doesn't overflow,
never that a specific interactive element remains reachable through normal navigation.

**How to apply:** for any future review of a "collapse N desktop panes into a mobile
single-pane flow" PR, after the standard overflow sweep, explicitly enumerate every button/
action inside each pane and trace the state-setter graph for a path to it that doesn't
assume something the action's own semantics contradict. Confirmed via a live DOM
`is_visible()` check plus a grep of every `setMobilePane`-style call site - cheaper and more
definitive than screenshotting every possible navigation sequence.

See [[jengomail-frontend-no-responsive-css-3544-refined]] for the original refinement notes.

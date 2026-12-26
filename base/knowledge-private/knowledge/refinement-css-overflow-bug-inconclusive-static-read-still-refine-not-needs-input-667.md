---
name: refinement-css-overflow-bug-inconclusive-static-read-still-refine-not-needs-input-667
description: Refining a fresh CSS/layout bug report whose static code read looks structurally correct - refine anyway (name the uncertainty in Technical notes), don't default to needs-input just because a static read couldn't reproduce it
metadata:
  type: project
---

Task 667 (TaskManager/JengoWork board 3): "in task edit screen there is no scrollbar so
content falls out of the screen." Reading `frontend/src/TaskEditor.tsx` +
`.task-editor-*` in `App.css` showed the fullscreen editor (shipped by task 48,
`74c6b8f`) already sets `.task-editor-detail { overflow: auto }`, and the height chain
from `html/body/#root` down through `.app` / `.app-body` / `.main-pane` is fully bounded
(`height:100%` -> `flex:1` + `overflow:hidden` at each level) - the standard, correct
flexbox-scroll pattern. On paper this should already scroll correctly in every modern
browser.

The report is dated the same day as this refinement pass, not stale, and a very recent
change (`59fcfc5`, task 477, merged 3 days earlier) added a Comments/History/Active tabs
block that materially increased how much content the pane holds - plausible trigger for
a previously-latent overflow issue becoming visible for the first time, even though the
static CSS read doesn't show an obvious defect.

**Decision made:** refine anyway, don't route to `needs input`. The
`refinement-diagnostic-fork-needs-reporter-facts` pattern
([[refinement-diagnostic-fork-needs-reporter-facts]]) applies when the ticket is a real
either/or that ONLY the reporter's specifics can resolve (e.g. "is this a bug or working
as designed"). This is not that shape: regardless of which of "genuine flexbox edge case"
or "already fixed, needs a repro I haven't found" turns out to be true, the same next
action applies - a TODO-dispatch implementer opens the screen with a long
description/many comments at a reduced window height and either sees the bug (fixes it)
or doesn't (closes out citing the screenshot). The task is self-verifying at
implementation time; refinement doesn't need to pre-resolve the root cause, only scope
the repro precisely enough that "did it reproduce" has an unambiguous answer.

**How the spec captured the ambiguity instead of hiding it:** the Technical notes section
named the specific already-correct CSS (`overflow: auto` on `.task-editor-detail`) so the
implementer doesn't start from a wrong assumption that this is an obviously broken/missing
rule, pointed at the recent tabs commit as the likely trigger, and said explicitly to
check for a flexbox min-height edge case before assuming a rewrite is needed - so a static
read that comes back clean still produces a spec that saves the next agent from repeating
the same investigation from zero.

**Principle:** during refinement, "I read the code and it looks like it should already
work" is not evidence the bug is fake and is not, by itself, grounds for `needs input`.
`needs input` is for a genuine the owner-judgment call or a fact only the reporter has
([[todo-task-own-dod-requires-pre-implementation-human-goahead]],
[[refinement-diagnostic-fork-needs-reporter-facts]]) - not for "I couldn't personally
reproduce it via static reading." When the task's own Done-when/How-to-test can be made
concrete and machine-checkable-at-implementation-time (a screenshot at a named viewport
size with named content), that's enough to refine; write what you found (even if
inconclusive) into Technical notes so it isn't lost.

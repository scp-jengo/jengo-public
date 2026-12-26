# a client Insights: task's cited line range undersold the real dead-link surface (869etnx8n)

Task 869etnx8n ("Remove the 4 dead dashboard nav links") named an exact fix location in its
technical notes: `page-a client-dashboard.php:102-108`, the 4 broken nav tabs. That citation was
correct but incomplete — the same file had a second, separate dead link to one of the same 4
routes (`/research/`), a "View progress" button inside the unrelated "Research Agent" card
further down the page, that the technical notes never mentioned.

A fix scoped literally to the cited line range would have left that second link live and 404ing,
silently failing the task's own Done-when item ("No other page/component on the site links to
these 4 URLs") and its machine-checkable test (a repo-wide/page-wide grep for
`href=.*"(research|documents|media|analytics)"`).

**Lesson:** when a task supplies both (a) a specific file:line citation and (b) an explicit
machine-checkable test, run the actual test command (or the closest practical equivalent — here,
`grep -rn` for the target strings across the touched file and the wider theme) against the real
fix before finishing, rather than trusting that the cited lines are the complete scope. Technical
notes are written by whoever filed the task from a quick read; they are a starting pointer, not a
scope boundary.

Also confirmed on this task: a design-question comment ("maybe we should remove the whole page?")
that goes unanswered can still be considered resolved if a *later* edit to the task description
locks in a narrower scope consistent with one of the options (here, the Done-when list explicitly
required Dashboard/Registers tabs to keep working, which rules out deleting the page). Compare
`date_updated` against the comment's `date` — an edit after the comment is a stronger signal than
silence.

# reviewer.verdict event schema assumes a PR; content-only review tasks have none (task 1447)

`events/SCHEMA.md`'s `reviewer.verdict` event marks `refs.pr` as required and frames the whole
event around a code-PR review (`payload: {"verdict": "approved"|"changes_requested",
"issue_count": <int>}`, `outcome`: success for approved / partial for changes_requested). This
assumes every REVIEW-dispatch task has a PR to point at.

Not all REVIEW-dispatch tasks do. JengoWork task 1447 (a client project review-platform draft) had
"How to test: Manual only ... There is no code path or build for this task" in its own
description — the deliverable was a ClickUp/JengoWork comment (a written story + platform
recommendation), not a diff. Reviewing it meant checking the comment's content against the
task's own explicit acceptance criteria (fabrication check, real trade-off, and a
Solution-paragraph requirement — propose unified-vs-split story framing — that the narrower
"How to review" bullets didn't repeat but the full spec did name), not `gh pr view`.

**Why:** the event schema's "Omit keys that never apply to that event type rather than inventing
new ones" general rule doesn't resolve `refs.pr required` for a review type that structurally has
no PR. Appending a `reviewer.verdict` line with `refs.pr: null` would violate the documented
schema; skipping the event entirely (as this session did, treating it like the silent-exit case)
under-reports genuine review work done on this class of task.

**How to apply:** until the schema is amended (candidate: relax `refs.pr` to nullable for
content-only reviews, or add a distinct `reviewer.content_verdict` event type), a reviewer
session on a no-PR content task should still do the real work — verify the deliverable against
the task's *full* written spec, not just the narrower "How to review" checklist bullets, which
can omit a requirement stated only in the Solution paragraph — but can skip the `reviewer.verdict`
append rather than force a schema violation. See [[jengo-agi-dual-tasksource-dedup-status-check-gap-159]]
for the general pattern of task-source/dispatch-type assumptions not holding for every task shape.

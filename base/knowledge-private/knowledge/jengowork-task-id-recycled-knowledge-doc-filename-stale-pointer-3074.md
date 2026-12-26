---
name: jengowork-task-id-recycled-knowledge-doc-filename-stale-pointer-3074
description: a JengoWork task ID embedded in an old knowledge-doc filename can now point to a completely unrelated, already-closed ticket - verify by content/date, never by re-fetching the number
metadata:
  type: project
---

While refining task 3074 (jengo-agi agent console + dispatch guardrails), two existing
knowledge docs cited task numbers to identify their source: `jengo-agi-on-demand-dispatch-
endpoint-bypasses-poller-guards-1182.md` (source: task 1182, PR #144) and `jengo-agi-rate-
limit-probe-manual-only-no-auto-recheck-798.md` (source: task 798 refinement). Both were
used to check whether the gaps they described were still live before scoping 3074's "not
limited" investigation.

Live `GET /api/v2/task/798` and `/task/1182` today return:
- 798 -> "Auto-probe rate-limit status on a jittered interval instead of waiting for full
  backoff" - status `done`. This one actually matches the doc's content (the fix the doc
  anticipated) - safe to treat as resolved.
- 1182 -> "ClickUp worker: never pick up tasks with a human assignee (guard failed 02-09)" -
  status `done`, but this is a COMPLETELY UNRELATED ticket to the on-demand-dispatch-bypass
  finding the doc describes. The number has been reused for a different piece of work since
  the doc was written.

**Why this matters:** a doc's filename/frontmatter `source: task NNNN` records where the
finding came from AT THE TIME OF WRITING - it is not a live foreign key. Re-fetching that ID
later can silently return a different task's content with a matching "done"/"open" status
that looks like confirmation but isn't. Trusting the live fetch instead of the doc's own
prose would have wrongly concluded "1182 is done, so the on-demand-dispatch-bypass gap it
found is resolved" - it isn't (that finding was explicitly ruled "not a blocker, by design"
in-doc, unrelated to whatever closed the real live task 1182).

**How to apply:** when using an old knowledge doc to decide whether a described gap is
already fixed/filed, trust the DOC'S OWN prose/verdict (and its `date_integrated`) over a
fresh fetch of the number in its filename or `source:` field. If you need current status,
grep `jengo-knowledge-private/knowledge/` and `insights/insights.jsonl` for the topic/finding
itself, not the numeral - and if you do fetch the live task by that ID, sanity-check its
`name` against the doc's subject before treating the live task's status as the finding's
status. This is distinct from the already-documented "deleted dispatch task ID / relocation
duplicate" pattern (same-day duplicate creation) - this is long-horizon ID reuse for
unrelated tickets, a different failure mode with the same "don't trust the number alone"
fix.

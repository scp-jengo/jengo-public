---
name: jengo-agi-intake-board-fallback-removed-3835-pr207
description: reviewing a task's "reproduce with a concrete example" AC for a latent/preventive fix (never observed misfiring live) requires checking the actual live caller in its OWN repo, not just reading the fixed repo's diff
metadata:
  type: project
---

Review of task 3835 / PR <github-org>/jengo-agi#207 (see [[jengo-agi-task-intake-silent-board-guess-fallback-3835]]
for the full root-cause writeup). The task's own Done-when required "the wrong-board case is
reproduced with a concrete example: source, intended board, board it landed on" — but the fixed
bug (candidate B: `TaskIntakeService` guessing a board from `ClickUp:ListIds[0]`) had never
actually misfired live; it was found by code audit, not reproduction. The implementer's diagnosis
comment claimed "the one live user of it (meeting-notes ClickUp filing) already avoids it by
leaving it unconfigured, so it is not misfiring today."

**Why this needed checking, not inheriting:** that claim is about a DIFFERENT repo
(`jengo-live-meeting`) than the one the PR touches. Reviewing only jengo-agi's own diff cannot
verify it. Checked directly: `jengo-live-meeting/server.js`'s "File to ClickUp" draft-review
button posts to `/api/intake/task` with no `listId` field at all — exactly the shape that would
hit this bug — but that repo's own `AGENT_PROGRESS.md` records `JENGO_AGI_INTAKE_URL`/
`JENGO_AGI_INTAKE_API_KEY` were never configured on its live deployment, so the button already
throws a config error today and is unaffected either way. The claim held, but only verifiably by
grepping the OTHER repo's deploy state/progress log, not jengo-agi's own code.

**How to apply:** when a review task's own AC calls for reproducing a bug with a concrete example
and the actual fix targets a mechanism nobody has observed misfiring (a preventive/latent-bug
fix found by code audit), don't accept a "not misfiring today" claim about an external caller at
face value — grep that caller's own repo for whether it actually exercises the buggy path and
whether its deploy config would even reach it. This is the same discipline as the
DEFERRAL-TARGET CHECK / cross-repo verification patterns already documented, just applied to a
review-time claim about a sibling repo's runtime state rather than to a deferred task's scope.

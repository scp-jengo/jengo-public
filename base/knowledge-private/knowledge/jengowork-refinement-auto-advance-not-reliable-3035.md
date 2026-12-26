---
name: jengowork-refinement-auto-advance-not-reliable-3035
description: JengoWork's description+value+effort auto-advance-to-refined behavior did not fire on task 3035 despite all three fields being set together; a separate status PUT was needed
---

# JengoWork refinement auto-advance is not reliable — always re-GET and PUT status explicitly if still backlog

Existing knowledge (`jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392.md`,
task 392) documents that a single `PUT /task/{id}` supplying `description` + `value` + `effort`
together while a task is `backlog` can move it to `refined` by itself, with no `status` field in
the payload.

On task 3035 (2026-09-09), the identical pattern — `description` + `value` + `effort` +
`intent_confidence` all in one PUT while status was `backlog` — did NOT auto-advance. The PUT's
own response body echoed back `"status":{"status":"backlog",...}` unchanged. A follow-up
`PUT {"status":"refined"}` was required and succeeded normally.

Only difference from the task-392 case observed: this PUT also included `intent_confidence` in
the same payload. Not confirmed whether that field's presence suppresses the auto-advance, or
whether the auto-advance is simply flaky/non-deterministic server-side. Not worth a deeper dive
for one occurrence — logged here so a future session doesn't treat the auto-advance note as a
guarantee.

**How to apply:** the task-392 note's own advice already covers this correctly — "re-GET after
the description/value/effort PUT and read `.status.status` before deciding whether another PUT
is required." Follow that literally every time: never skip the explicit `status:"refined"` PUT
just because the auto-advance has worked before. Treat auto-advance as a possible bonus, not a
substitute for checking.

**Confirmed a second time** (task 3139, 2026-09-10, Lango board): identical non-fire.
`description`+`value`+`effort`+`intent_confidence` sent together on a `backlog` task (with
`value`/`effort` already non-null beforehand, re-sent unchanged) — response echoed
`status:"backlog"` unchanged, same as the 3035 case. A follow-up `PUT {"status":"refined"}`
succeeded immediately. Two-for-two on "always re-GET and PUT status explicitly" — treat the
auto-advance as effectively dead rather than merely unreliable until a future session sees it
actually fire.

**Confirmed a third time, and the open question resolved** (task 3567, 2026-09-17, a client
Insights board): PUT sent `description` + `value` + `effort` ONLY — no `intent_confidence`, no
other 4th field, exactly the task-392 "should auto-advance" shape. Response still echoed
`status:"backlog"` unchanged. This rules out the "maybe `intent_confidence`'s presence
specifically suppresses it" theory from the 3035 paragraph above: auto-advance failed here with
literally the minimal 3-field trigger and nothing else in the payload. Three-for-three now
(3035, 3139, 3567) on "never fires when checked" vs. one confirmed case (392) where it did.
Conclusion: treat auto-advance as dead/unreliable regardless of which extra fields are or
aren't present — always re-GET and send an explicit `status` PUT.

Related: [[jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392]]
Related: [[jengowork-score-fields-preset-without-refinement-3072]]

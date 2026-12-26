---
name: backlog-prerefined-scores-plus-unincorporated-later-comment-3614
description: A backlog task with value/effort/intent_confidence already set and a Definition-of-Ready-shaped description can still be genuinely unfinished if a human comment landed after that refinement pass and was never folded in
metadata:
  type: project
---

Task 3614 (a client project, JengoWork board 32/list 32) arrived at `backlog` with
`value=5`, `effort=2`, `intent_confidence=90` already set and a description already in the
required Problem/Solution/Done-when/How-to-test/How-to-review/Technical-notes shape — the
usual signal (per [[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]] and
[[jengowork-lango-board64-preseeded-backlog-verify-trim-advance-3150]]) that a prior session
did real refinement work and just never actuated the status PUT.

But `date_updated` on the task was AFTER the one existing comment's timestamp, and that
comment was from the owner adding real scope (an admin mode to see click counts per link, both
across all organizations and per single organization) that the existing description did not
cover at all. So the prior session's own refinement PUT post-dated the comment but ignored
it — the safe read is that finishing the status transition without reading the comment first
would have shipped a spec the owner had already amended.

**Why:** the "scores already set = just push the status PUT" shortcut only holds if nothing
material arrived after the scores were set. `date_updated` on the score-setting PUT vs. the
comment's own timestamp is the cheap check that catches this before trusting stale content.

**How to apply:** before treating a backlog task with non-null value/effort/intent_confidence
as merely needing its status flipped, always read the full comment thread and compare
timestamps. If a comment post-dates the last description update and adds/changes scope, the
description must be re-drafted to incorporate it before any status move — do not just re-PUT
the same status. This is a *third* branch alongside the two already documented
(auto-advance-missed vs. bulk-seeded-never-attempted): scores-set-but-a-later-comment-changed-scope.

Separately confirmed on this same task: the Technical notes section written by an earlier
pass named `ModuleSettings.php` as the file to change, but the actual redirect/counter logic
lives in `ShortLinks.php::maybe_redirect()` — `ModuleSettings.php` is only the module on/off
toggle registry. A task's own stated file pointer is not authoritative; grep the codebase
before trusting it, same lesson as
[[a client project-meta-half-3368-refined-pr4-live-only-predecessor]] (grep the live source,
don't trust the ticket's prose).

**Fourth branch (2026-09-29, task 4518, JengoKnowledge):** zero comments at all (so the
scope-changed-after-refinement branch above doesn't apply), scores genuinely honest and still
correct on re-derivation, and every technical claim in the description checked out live
(confirmed a specific PR merged, confirmed the described backend endpoints exist with the
exact request/response shapes claimed, confirmed the frontend already has API-client wrappers
for the feature with zero UI callers anywhere — genuinely greenfield, not partially built) —
but the description itself was template-incomplete: it had Problem/Solution/Done-when/
Technical-notes but was missing the mandatory How-to-test and How-to-review sections. The
right move here isn't "just flip the status" (the earlier-doc's implied null hypothesis) or
"treat as a scope change" (branch 3, which needs a real added/changed-scope comment to apply)
— it's a quieter fourth case: re-verify the existing content is still accurate, fill in
exactly the missing template sections without rewriting what was already correct, then advance
normally. Don't assume "scores already set + no comments" always means "just push the status
PUT" — check the description against the full Definition-of-Ready template shape too, not just
whether it reads as plausible prose.

**Fifth branch (2026-09-29, task 4517, JengoKnowledge, same day as the fourth):** zero
comments, scores plausible, and the description was template-COMPLETE this time (every
section present) — but one specific claim in the Technical notes was simply factually wrong:
"all entities are fetched for the graph page already" (offered as the reason a client-side
similarity check needs no new data fetch). Grepping the actual page it named
(`GraphPage.tsx`) showed it only ever calls `getGraph(slug, entityId, depth)` — a
depth-limited subgraph around ONE entity, never the project's full entity list. The rest of
the ticket's technical claims (the merge endpoint's exact behavior, an existing but
zero-caller API-client wrapper — the same greenfield signature as branch four) all checked
out live. This is a fifth, narrower case distinct from all four above: not missing sections
(four), not stale from a later comment (three), not auto-advance-missed or bulk-seeded
(one/two) — a single incorrect factual premise sitting inside an otherwise well-formed,
complete draft. It mattered here because the wrong premise silently drove a design choice
(which page to mount the new button on, and whether a new fetch was needed) that would have
sent whoever picked up the TODO dispatch down a dead end. Fix was targeted: keep everything
that checked out, correct only the wrong claim and the design choice it drove (client-side
fetch via the SAME `getEntities(slug, {page:1, pageSize:2000})` pattern three other pages in
this repo already use; mount point moved to the project-page toolbar, next to a sibling
"Clean edges" button, instead of the single-entity graph page). **Generalized takeaway across
branches four and five: never trust a pre-refined description's technical claims by
plausibility alone — grep the SPECIFIC file/endpoint/component it names, every time, even
when the rest of the draft reads as complete and correct.** A claim being embedded in an
otherwise-solid, template-complete draft is not evidence for its accuracy.

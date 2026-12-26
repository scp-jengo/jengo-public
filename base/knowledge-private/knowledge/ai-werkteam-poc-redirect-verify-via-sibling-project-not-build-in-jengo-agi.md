# AI-Werkteam PoC redirect: verify a sibling project's existing capability, don't build in jengo-agi

## What happened

Task 869eg7cw0 ([PoC-4] Offerte-intake-assistent demo) sat at `todo` after an earlier
session correctly parked it `blocked` on a not-yet-created "Demo Factory" TaskManager
board (see `clickup-task-relocation-to-taskmanager-board-not-yet-created-869eg7cw0.md`).
A week later the owner posted a fresh comment reframing the whole approach — not just on
this task, but simultaneously on both siblings ([F4.1] 869efw3e6, [PoC-3] 869eg7cv6):

- 869eg7cw0: "this should be done in synchronicity with the meeting tool... so not much
  has to happen in jengo-agi except verifying that the right code and tasks for it exist
  in the meeting tool and are implemented."
- 869efw3e6 (parent epic): "when everything is implemented in the meeting tool we can add
  a button to jengo agi maybe to start an instant meeting"
- 869eg7cv6 (sibling PoC-3): "this means building a separate app for it and have it have
  its own repo, board etc. jengo-agi is just the tool in which it is monitored and
  maintained"

**The architecture clarification, stated plainly across all three**: jengo-agi is the
orchestrator that monitors/dispatches work — it is not where PoC demo apps get built.
Each PoC either (a) gets its own separate repo+board (PoC-3's white-label booking demo),
or (b) piggybacks on an already-existing sibling project's capability if one already does
most of the job (PoC-4 piggybacks on `jengo-live-meeting`, which already has a
meeting-record → transcript → structured-output pipeline from earlier, unrelated tickets
361-364/400-405).

## The verification chain that was actually needed

A "just verify it" instruction from the owner is not zero-effort — it required tracing
across three separate systems to actually confirm the claim:
1. ClickUp task 869eg7cw0's own comment (the owner's claim).
2. TaskManager `Meeting Agent` board (id 6) — found tasks 404 (host meetings in-app) and
   405 (transcript → draft tasks/agenda/priority pipeline), both status `feedback`.
3. The actual `jengo-live-meeting` GitHub repo — `gh pr list --repo <github-org>/jengo-live-meeting
   --state all` showed all 5 PRs (361/364, 400, 401, 404, 405) MERGED to master.
4. Read the merged `server.js` + `docs/mode-and-task-integration-plan.md` directly to
   confirm the Done-when criteria (host-reviewed accept/reject, JengoWork as the proven
   default filing path bypassing jengo-agi's own known `TaskIntake:ClickUpListId` gap)
   were genuinely implemented, not just claimed in a PR title.
5. Cross-checked jengo-agi's `project-configuration.json` to confirm the polling
   integration (`JengoWorkListId: 6`) was already live with "zero new jengo-agi code"
   needed — this line is literally asserted in the merged plan doc itself.

## The real finding: deploy-drift, discovered as a side effect

Step 4/5's code-level verification would have reported "fully implemented" — but a
direct filesystem check of the actual deployed instance (`C:\meeting` on this dev server,
[[dev-server-ip-is-localhost]]) showed `server.js` dated Aug 4, predating
*all five* of the merged PRs (Aug 12–15). The code exists and is correct; it is not live.
This is the same systemic gap as [[jengoagi-deploy-drift-gap]] and
[[jengo-agi-orchestrator-requeues-already-shipped-tasks]], but caught here on a sibling
project (jengo-live-meeting), not jengo-agi itself — the drift detector isn't project-
scoped, it's systemic to how this fleet redeploys after a merge.

## Why it matters to Jengo

**How to apply:** when a task's own comment says "verify X is already implemented
elsewhere" (a redirect to a sibling project), do not stop at "the code is merged" — a
merged PR is not the same claim as "this works right now if a prospect visits the demo
today." Always cross-check the actual deployed artifact's timestamp/version against the
latest merge date on that project, the same way `jengoagi-deploy-drift-gap` already
tracks for jengo-agi itself. Route the task to `needs input` (not `review`/`testing`) when
the redirect also surfaces a genuine open question the human framed but didn't fully
resolve (here: does the existing generic draft-task output count as satisfying the
original PDF-with-anti-hallucination-guardrails requirement, or is that still a gap?) —
don't unilaterally decide a scope question that direction hasn't settled.

## Addendum 2026-08-17 — same routing applied to the parent epic 869efw3e6

A concurrent session dispatched separately on 869efw3e6 (the parent epic, "[F4.1]
Demo-omgeving: echte taak live uitvoeren tijdens het 20-minutengesprek") independently
found the same redirect quote on that task ("just like 869eg7cw0 this is mostly related
to the meeting tool... maybe start an instant meeting") and applied the identical
`needs input` routing — plus one factor specific to that task: its own two HARD
PREDECESSORS named in its Done-when list (869efuk6t, hoofdtaak; 869efw35j, [F0.1] fase-0
decisions — both gate on the still-unresolved "uitvoer-machine" choice) were *also* both
still `needs input`, independently of the meeting-tool redirect. Either blocker alone
would have been sufficient to route away from implementation; both applying together is
strong confirmation this epic is not agent-actionable right now. No PR or worktree existed
for 869efw3e6 (confirmed via `gh pr list --search`, `git worktree list` filesystem scan).
Posted a consolidating comment on 869efw3e6 asking the owner to confirm whether F4.1's scope
is now narrowed to "add a start-instant-meeting button in jengo-agi once the meeting tool
is ready" (replacing the original 15-minute live-demo-script spec), and whether the
still-nonexistent "Demo Factory" TaskManager board plan is superseded by this redirect.
**Takeaway:** when a scope-redirect comment is posted identically across sibling tasks,
check every sibling's own independent blockers too — a redirect resolving the *shared*
ambiguity doesn't clear a task-specific predecessor gate that comment never addressed.

## Addendum 2026-08-25 — same task reappears under a new ID after ClickUp->JengoWork migration, with zero carried-over context

PoC-4 resurfaced as JengoWork task 585 (board 1, `backlog`), a fresh integer ID from the
platform migration, not the old `869eg7cw0`. Its single comment was the owner's identical
redirect worded slightly differently ("you need to make tasks in the meeting tool as well
to solve this"). Nothing on task 585 itself — no comment, no field, no link — referenced
the prior investigation or its `needs input` conclusion; the only way to find it was
grepping this knowledge doc for the task's title text before drafting a spec from scratch.

**The gap this confirms:** a task-manager platform migration (ClickUp ID -> JengoWork
integer ID) does not carry forward institutional memory captured only in a task's own
comment thread — only what's independently indexed here (by title/topic, not by the old
ID) survives. Re-verified live and found unchanged 8 days later: jengo-live-meeting's URL
still 502 (board 6 task 466 still `blocked`), pipeline tasks 404/405 still `feedback`, dev
server's `server.js` still dated 2026-08-04 (stale). Applied the identical `needs input`
routing, restating the same open question (does PoC-4 reuse only jengo-live-meeting's
LLM-extraction *pattern* in a separate build, or become a new mode inside jengo-live-meeting
itself) plus the still-broken dependency as evidence.

**How to apply:** when refining any task whose title matches a `[PoC-N]`/numbered-series
tag from a plan already documented here, grep this repo's `knowledge/` and
`insights/insights.jsonl` for the plan name or series tag *before* drafting a fresh spec,
regardless of whether the task's own ID, comment thread, or system (ClickUp vs JengoWork)
matches anything previously seen — the ID is not a reliable link key across a platform
migration, but the title/topic still is.

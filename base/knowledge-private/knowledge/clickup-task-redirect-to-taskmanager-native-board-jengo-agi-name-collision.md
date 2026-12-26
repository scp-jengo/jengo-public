# ClickUp ticket redirected to TaskManager's own board — "Jengo AGI" name collision trap

**Status:** ACTIVE
**Origin:** ClickUp task 869efw35z ([F1.1] TaskManager multi-tenant), 2026-08-17

## The pattern

the owner can redirect a ClickUp ticket mid-flight with a short, informal comment saying the
work should be tracked as a task **inside TaskManager's own board system**, not orchestrated
via ClickUp/jengo-agi. This is a *routing* instruction, not a go-ahead to implement — do not
confuse it with authorization to start coding.

Concrete trigger on 869efw35z: `"dit moet een task voor de task manager zijn niet voor jengo
agi? zorg dat daar de juiste taak of taken zijn toegevoegd dan is deze taak klaar"` — no
`- Jengo (AI)` signature (unlike Jengo's own prior comment on the same task), casual/typo'd
Dutch, ends in a question mark. Contrast that shape against a Jengo-authored comment before
treating an ambiguous "the owner"-attributed comment as genuinely his — the ClickUp
account is a shared API key, both post under the same username.

## The name-collision trap

TaskManager (the self-hosted ClickUp replacement, `<internal-url>`) has its
own board named **"Jengo AGI"** (board id 1) *and* a separate board named **"TaskManager"**
(board id 3, its own dev backlog — tasks like #39/#44/#48/#49 referenced elsewhere in memory
live here). This exactly mirrors the ClickUp list this ticket lived in, also called "Jengo
AGI". A literal reading of "task voor de task manager... niet voor jengo agi" is ambiguous
between (a) ClickUp-list vs TaskManager-app, and (b) TaskManager's own "TaskManager" board vs
its own "Jengo AGI" board — until you notice the board names match the comment's wording
exactly. Resolve by checking `GET /api/boards` (TaskManager) for the live board list before
guessing.

## Resolution used (869efw35z)

1. Confirmed the HARD PREDECESSOR named in the ticket (869efuk6t open punt 1, client identity
   model) was still `needs input` live — this session did NOT implement anything.
2. Fetched TaskManager boards (`GET /api/boards`, agent API key — vault entry) and found board 3 = "TaskManager" is the natural home (same board that already holds
   the app's own feature backlog).
3. Checked board 3 for an existing duplicate task by title/topic — none existed.
4. Created a new WorkItem there (`POST /api/items`, `swimlaneId` = the board's "needs input"
   lane id, NOT "backlog" — since a full Definition-of-Ready spec already existed, skipping
   redundant re-refinement) carrying the full Problem/Solution/Done-when/How-to-test/How-to-
   review/Technical-notes spec, a cross-reference back to the ClickUp ticket, and the still-
   open predecessor blocker.
5. Verified the new task live via `GET /api/tasks/{id}`.
6. Posted ONE ClickUp comment linking the new TaskManager task id + board + lane, restated the
   still-unresolved predecessor, and set the ClickUp ticket to `testing` (the agent status
   ceiling) rather than `done` — even though the owner's own phrasing said "then this task is
   done", Zero-Tolerance Rule 3 (never move to done) still applies; the human closes it.

## Why this generalizes

Other same-cluster F-series tickets (869efw35j/p/t, 869efw366/36a, 869efw3e1/3e6, 869efw36n/36t,
869efw39j/39m — see `ai-werkteam-f0-cluster-needs-input-confirmed-via-hoofdtaak-precedent.md`
and its addenda) sit in the same ClickUp "Jengo AGI" list and describe TaskManager-app-native
features. A same-day redirect on one sibling is a signal to check the others for an identical
comment before re-running the standard implement-in-repo flow — this may be a cluster-wide
routing change (dogfood TaskManager's own board for TaskManager's own feature backlog), not a
one-off.

## VerifyGateService gotcha carried over from ClickUp

TaskManager enforces the identical agent-status-ceiling rule ClickUp's own zero-tolerance rule
3 encodes: `CheckTargetLane` 403s an agent user creating/moving a WorkItem into a
`testing`/`done`/`closed`-kind lane. Creating directly into "needs input" (an `intake`-kind
lane) is allowed — mirrors exactly what an agent may do on ClickUp.

## Connections
- [[ai-werkteam-f0-cluster-needs-input-confirmed-via-hoofdtaak-precedent]]
- [[ai-werkteam-poc-redirect-verify-via-sibling-project-not-build-in-jengo-agi]] (same-day
  sibling redirect pattern, different target: meeting-tool piggyback instead of TaskManager
  board relocation — two independent redirect shapes hit this cluster the same day)

## Update 2026-08-17 (second occurrence) — 869efw36t ([F2.3] supervisiegate)

Same-day, predicted-in-advance sibling hit: this doc's own "Why this generalizes" list already
named `869efw36n/36t` as expected candidates. 869efw36t's lone comment used a different, more
oblique phrasing than 869efw35z's — `"all of this needs to be part of the final solution that
is built. 869eg7cw0 verify with these tasks what the exact situation is and add tasks in the
corresponding boards for building the things that still need to be done."` — no explicit board
name, cross-references an unrelated PoC ticket (869eg7cw0, the meeting-tool redirect cluster).
Read in light of the F1.1 precedent this doc already recorded, the correct decode is: apply the
same verify + transplant-to-TaskManager-board-3 treatment, not "go read 869eg7cw0's instructions
literally." Applied identically: created TaskManager task #461 (board 3, "needs input" lane 32)
carrying over the full spec, verified live, posted one ClickUp comment, set ClickUp status to
`testing`.

**New finding this occurrence:** F2.3's own Technical notes explicitly ask to reuse "the pattern
Jengo's own ClickUp workflow already applies (only humans move tasks to done/final)." That
pattern is not just a policy convention to imitate in new code — it is the *exact same
already-implemented mechanism* this doc's "VerifyGateService gotcha" section describes
(`TaskManager.Api/Services/VerifyGateService.cs`: `CheckTargetLane` + `LaneKinds.HumanOnly`,
403 + violation-log for agent accounts). No new authorization mechanism needs to be designed or
built for the AI-Werkteam client-facing supervision gate once the client board exists (F1.1,
TaskManager task #460) — it only needs a human-only lane configured on that board and the
existing gate reused. Recorded this explicitly in TaskManager task #461's description so the
eventual implementer doesn't re-derive or re-invent it.

Also confirmed this occurrence: F1.1's `testing` status on 869efw35z does **not** mean the
client-board/workspace feature is built — it is purely an administrative "spec transplanted,
ClickUp side closed out" marker. TaskManager task #460 itself still sits in `needs input`,
blocked on the identical hoofdtaak decision. Don't read a same-cluster sibling's ClickUp
`testing` status as evidence of a shipped feature without checking the linked TaskManager task's
own live status first.

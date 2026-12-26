---
name: agi-monitored-badge-sync-4460-cross-repo-caller-never-tracked
description: Task 4160's TaskManager PR #193 shipped a receiving endpoint for a two-repo sync feature and named its own caller "upcoming" in the PR body, but no task/ticket was ever filed for that caller — the feature silently stalled until the owner re-reported the identical symptom under a brand-new task (4460). Task 4460 built the caller and ran a live two-way reconciliation between JengoWork's agi_monitored flag and jengo-agi's actual poll set.
metadata:
  type: project
  task: 4460
  related_task: 4160
  date: 2026-09-29
---

# Task 4460: cross-repo receiver/caller split silently stalled a feature for days

## What happened

Task 4160 ("Sync the AGI-monitored board badge from Jengo AGI's project list") correctly
diagnosed the root cause (TaskManager's `Board.AgiMonitored` is a hand-flipped flag, jengo-agi
never writes it) and specced a push design: jengo-agi calls a new TaskManager endpoint with its
current poll set. PR #193 shipped ONLY the TaskManager side (`PUT /api/boards/agi-monitored`)
and removed the manual toggle UI — its own body said the jengo-agi caller was "upcoming." No
JengoWork task was ever filed for that caller. The PR merged, the task moved to `review`, and
because nothing was left `todo`/`backlog` naming the missing half, it was invisible to every
poll-driven dispatch mechanism. Ten+ days later the owner reported the exact same symptom
(JengoKnowledge board showing AGI-monitored with no matching Jengo AGI project) as a brand-new
task (4460) rather than a reopened 4160 — the two tickets never cross-referenced each other
until this session found 4160 via a topic-keyword git-log-adjacent search (reading the
knowledge doc already filed for 4160's own refinement, which named PR #193 and the "upcoming"
caller explicitly).

## The general failure mode

This is a sharper variant of the "DEFERRED-SCOPE FOLLOW-UP MUST BE FILED, NOT JUST PROMISED"
pattern already in the TODO-dispatch protocol (confirmed on task 869e33xgf) — but one level
worse: that pattern is about a PR narrowing its OWN scope and promising a follow-up in the SAME
repo/task family. Here the promise was for a DIFFERENT REPO'S half of a two-repo feature
(TaskManager ships the receiver, jengo-agi was meant to ship the caller) — there was no single
task whose Done-when could even flag "the other half is still missing," because the two halves
were never modeled as one task with two deliverables. A cross-repo push/pull sync design is
structurally exposed to this: shipping the receiving endpoint always LOOKS complete (it builds,
it has a test plan, PR merges clean) while being entirely inert until the caller exists.

## What to do differently

When a task's own design spec says "component A pushes to component B" (or pulls from), and
the implementing PR only covers one side because the other lives in a different repo/service:
before marking that task `review`/`done`, either (a) implement both halves in the same session
if both repos are reachable, or (b) file a SEPARATE, real JengoWork task for the missing half
RIGHT THEN — not just a sentence in the PR body — and link it back from the original task's own
ClickUp comment. A PR body's "upcoming" is not discoverable by the orchestrator's polling loop;
only a real task in `todo`/`backlog` is.

## The reconciliation technique (reusable)

For any two-system "flag X should mirror system Y's real state" drift check: fetch both sides'
full lists via their own APIs (`GET /api/projects` from jengo-agi's loopback :8199, `GET
/api/boards` from TaskManager with the agent key), apply the SAME filter the real consumer
applies (grep the actual polling code — `JengoWorkMonitor.PollForNewTasksAsync`'s own
`Enabled && MonitoredStatuses.Count>0 && UsesJengoWork && JengoWorkListId` filter, not a
guessed approximation), then diff both directions (which flagged boards have no matching
polled project; which polled projects have no matching flagged board). Confirmed on task 4460:
this surfaced 8 over-flagged + 3 under-flagged boards in under 10 lines of Python, and directly
matched the counts task 4160's own refinement had already found ten days earlier (proof the
underlying poll set hadn't meaningfully changed, only drifted further from the badge).

## A registered-but-never-polled board can still be real production work

JengoKnowledge (board 75) had zero jengo-agi project entry yet was a largely-shipped, actively
developed real product (see [[jengoknowledge-jk-platform-state-plus-board-n-list-id-convention-4398]])
— the work happening there was NOT coming from this orchestrator's automated poll loop at all
(interactive/manual sessions, most likely). Don't assume "no AGI project = no real work
happening" when auditing a board; check the board's own task history for genuine activity
before deciding whether the right fix is "register it" vs. "the flag was just always wrong."

## Live low-risk data-correction actions don't need a deploy

Running the actual `PUT /api/boards/agi-monitored` call by hand (using the same vault
credential already used for other TaskManager API reads) against the LIVE TaskManager, using
data computed from the LIVE jengo-agi poll set, corrected all 10 real mismatches immediately —
no jengo-agi deploy needed, since this is a normal authenticated API call to a DIFFERENT
already-deployed service, not a jengo-agi code change taking effect. This is the same class of
action as the established "POST /api/projects on the live loopback" pattern (task 3822) —
useful whenever a task's fix is expressible as calling an already-shipped endpoint with
correct data, distinct from deploying new code.

## Connections

- [[taskmanager-agi-monitored-badge-drift-push-sync-spec-4160]] — task 4160's own refinement,
  including the exact same 17-boards-mismatched count from ten days earlier and the PUT
  endpoint's trap (never reuse `PUT /api/boards/{id}`, it silently nulls `FolderId`).
- [[jengo-agi-project-registration-hand-edit-lost-use-post-api-projects-plus-zero-code-audit-3822]]
  — the established `POST /api/projects` live-registration pattern this task reused.
- [[jengoknowledge-jk-platform-state-plus-board-n-list-id-convention-4398]] — confirms
  JengoKnowledge was real, active work despite having no AGI project entry.

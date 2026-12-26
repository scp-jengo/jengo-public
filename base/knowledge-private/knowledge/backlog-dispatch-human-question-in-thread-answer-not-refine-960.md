---
name: backlog-dispatch-human-question-in-thread-answer-not-refine-960
description: >
  A backlog-refinement dispatch can land on a task whose thread already has a real PR
  and ends with a direct, unanswered question FROM the human ("so what do we do about
  it?") rather than more agent activity. Answer the question with a comment and
  reconcile status - do not mechanically draft a fresh Problem/Solution/Done-when spec.
  Also: a sibling task's own "correction" note about a PR's shipped state can itself be
  stale/wrong - verify the PR live (gh pr view --json files/additions) before trusting it.
metadata:
  type: project
---

## What happened (task 960, SEO God board, 2026-09-01)

Task 960 ("Regression Escalation") was dispatched as a plain BACKLOG-refinement job.
`GET /task/960` showed status still `backlog` (orderindex 0, below `refined`), so the
LIVE-STATUS GUARD did not block proceeding - but the comment thread told a very
different story than "fresh backlog idea":

- A prior session had already built and pushed PR #757 (SEO God) implementing exactly
  what the task asked for (paste-back tracker link + auto-reopen + 3-regressions
  mandatory-review escalation), with real tests, disabled by default.
- The PR was left open, unmerged, because sibling task 943 named an open design
  question ("paste-back vs auto-create the tracker task") as explicitly the owner's call,
  not one to default through.
- A later comment on the same thread (3240) sharpened the whole diagnosis: most of the
  historically-cited evidence (WAF-block finding filed 12+ times) was NOT tasks being
  closed and then regressing - it was a *different* bug (the audit agent's dedup check
  only looking at todo/backlog, so anything in blocked/feedback/etc. looked "already
  closed" and got silently re-filed). That bug was already fixed and merged elsewhere
  (jengo-agi PR #128).
- The thread's last comment was the owner himself: **"so what do we do about it?"** - a
  live, open question, not a re-queue artifact and not a comment claiming completion.

## The gap this closes

None of the five documented BACKLOG-dispatch shortcuts (already-shipped PR, external
self-report, test artifact, live-infra-symptom, deleted-dispatch-ID) cover "the thread
ends with the human asking a direct question." The instinct under a refinement dispatch
is to draft Problem/Solution/Done-when regardless - which would have buried the owner's
actual question under a generic spec and produced zero answer to what he asked. The
existing LOW-END BLIND SPOT guidance already says "if the thread shows PRs, verify live,
don't refine, reconcile status instead" - this generalizes that one step further: when
the last event in the thread is literally the human's own question, the correct output
of the session is an answer to that question (a normal ClickUp comment), not a spec
rewrite, and the status should land on whatever reflects the actual blocker (`needs
input` here - a genuine pending decision, not a re-queue glitch).

## The second-order verification trap

A separate task (1008, taskmanager board) contained its own "Correction:" note claiming
PR #757 "ships no code - one plan-only commit." This was flat wrong: `gh pr view 757
--json files,additions` showed 17 changed files, 8745 additions, real service classes
(`JengoWorkTrackerService.cs`), a real EF migration, and passing unit tests matching the
task's own acceptance language almost verbatim. Had this been trusted without a live
check, the session would have wrongly concluded PR #757 needed to be built from scratch.
**A task's own "correction" about a third artifact's state is exactly as unverified as
an agent's own completion claim - re-verify live (`gh pr view --json files,additions` /
`gh pr diff`) before trusting it, even when the correction reads confidently and was
written recently.**

## How to apply

On any BACKLOG dispatch: read the full comment thread before drafting anything,
regardless of orderindex. If the last comment is a live human question (not a status
narration, not another agent's "done"), answer it directly in one plain-language
comment and pick the status that matches the real blocker - do not run the standard
refinement template on top of it. If the thread cites another PR's state (via a
sibling task's notes or an earlier agent's comment), confirm it with a live `gh pr
view`/`gh pr diff`, not by trusting the most recent written claim about it.

See also: `knowledge/backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md`,
`knowledge/refinement-diagnostic-fork-needs-reporter-facts-not-the owner-decision.md`.

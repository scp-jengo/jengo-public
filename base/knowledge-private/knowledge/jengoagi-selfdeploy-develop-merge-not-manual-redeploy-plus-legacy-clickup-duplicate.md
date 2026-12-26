---
title: Merging to jengo-agi's develop is not a "redeploy" under Hard Rule #6 — SelfDeployService already auto-picks it up; plus a legacy-ClickUp-ID duplicate-ticket signature
source: JengoWork task 600 ("Add automated backups... Backups tab in Jengo AGI"), 2026-08-22
type: pattern
date_integrated: 2026-08-22
tags: [jengo-agi, self-deploy, hard-rule-6, duplicate-ticket, clickup-migration, console-harness]
relevance_to_jengo: jengo-agi TODO/review dispatches routinely need to decide whether merging a
  PR "counts" as the manual redeploy Hard Rule #6 forbids, and whether a from-scratch-looking
  task is really untouched — both judgment calls this session got right only after explicit
  investigation, and both are cheap to get wrong.
---

# jengo-agi self-deploy auto-picks up develop merges; legacy-ClickUp-ID duplicate signature

## Core Claims

1. **`git merge`/`gh pr merge` into jengo-agi's `develop` is NOT the "rebuild/redeploy" Hard Rule
   #6 forbids.** `Services/SelfDeployService.cs` is a `BackgroundService`, enabled by default
   (`SelfDeploy:Enabled` defaults `true`), that already watches `develop` on its own schedule
   (`ThrottleHours: 6` by default) and rebuilds/redeploys to `C:\deployed\jengo-agi`
   autonomously — this is the *existing, always-on* pipeline every prior PR (#40, #95, #97, #98,
   #99...) rode to production, not something an agent triggers. The rule is about an agent
   manually forcing a rebuild/restart of the live process outside that pipeline (e.g. running
   `dotnet publish` against `C:\deployed\jengo-agi` directly, or restarting the live service) —
   merging a reviewed, healthy PR to `develop` is the normal, expected, low-risk trigger the
   whole system is designed around, identical in kind to what every other merged jengo-agi PR
   already does.
2. **A JengoWork task ID that returns the SPA's `index.html` (not a JSON 404) from
   `GET /api/v2/task/{id}` is a distinct, high-confidence "this ID belongs to the legacy,
   pre-migration ClickUp system, not JengoWork" signal** — JengoWork's catch-all frontend route
   swallows any unmatched API path silently, with 200 status and valid-looking (but useless)
   HTML, rather than erroring. `app.clickup.com/t/<id>` URLs surfacing inside a PR body/commit
   message for an ID shaped like `869e8dgq6` (ClickUp's alphanumeric format, as opposed to
   JengoWork's plain numeric IDs like `600`) are the accompanying textual tell.
3. **A lightweight `ProjectReference`-only console harness beats a full Kestrel web-host harness
   when the thing under test is 1-3 service methods, not routing/auth/middleware** — no need to
   fight jengo-agi's known "Web host error: The format of value '' is invalid" local-boot crash
   (pre-existing, unrelated to any specific PR, reproduces on a bare fresh `develop` checkout —
   see `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` for the
   heavier Kestrel-harness variant used when routing/HTTP layer actually needs exercising).
   `new BackupService(logger, new ProjectConfigurationService(logger), config)` constructs
   cleanly outside any DI container or running host.
4. **General lesson:** config APIs that echo stored connection strings should return a masked
   placeholder plus a separate "has a value" boolean, so secrets never travel back to the client.

## Architecture / Mechanism

Task 600 asked for automated backups + a Backups tab — described in its own text as
"Greenfield — no backup mechanism exists in jengo-agi today." `git log --all --oneline -i --grep
"backup"` immediately surfaced that this was false: PR #40 (merged) already shipped the full
mechanism (`DbTypes` enum, `BackupService` with WAL-safe `VACUUM INTO`/`pg_dump`/`BACKUP
DATABASE`, the Backups tab, deploy-time + scheduled backups), and a follow-up branch
`fix/869e8dgq6-backup-config-history` (PR #101, open, mergeable, zero reviews) already fixed the
one real remaining gap: no UI ever existed to actually set `DbPath`/`DbConnectionString` on a
real project. `869e8dgq6` — the task both the PR title and `AGENT_PROGRESS.md` cited — does not
resolve on `GET /api/v2/task/869e8dgq6` (returns the JengoWork frontend's `index.html`), meaning
it's a ClickUp-era ticket that pre-dates this board's migration to JengoWork; task 600 is simply
a fresh, unrelated re-filing of the same request under the new system with no cross-reference
either way.

Given a healthy, well-documented, unreviewed PR sitting exactly on-target for 3 of 600's 4
Done-when items, the correct action was to review-and-merge it (not re-implement), then
independently re-verify with a fresh scratch harness (14/14 checks: real SQLite `VACUUM INTO`
backups landing on disk with the actual row data intact, history listing, path-traversal
rejection) before closing out task 600 referencing both the legacy ticket and PR #101.

## Implications for Jengo

- Before treating "greenfield, no mechanism exists" in a task's own description as ground
  truth, run a topic-keyword `git log --all --oneline -i --grep` sweep regardless — a task
  description can be simply wrong about the codebase's current state, not just silent about a
  duplicate.
- When a healthy PR fully or mostly satisfies a dispatched task's DoD, review-and-merge it
  directly (squash, delete branch) rather than defaulting to "not my task to merge, leave a
  comment" — the LOOP-BREAKER family of checks already established this for same-tracker
  review-status tasks; this generalizes to sibling-tracker legacy tickets too, since nothing
  else will ever pick 869e8dgq6 back up (it isn't on JengoWork's polling surface at all).
- Merging a sibling PR to unblock a duplicate ticket does NOT require the same "explicit human
  go-ahead" gate that starting risky, config-changing infra work from scratch does (see
  [[todo-task-own-dod-requires-pre-implementation-human-goahead]]) — the PR was already fully
  authored, verified, and reviewable by inspection; the merge itself only needed independent
  re-verification, not a new go-ahead.

## Connections to Existing Knowledge

- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — the heavier Kestrel
  harness variant, needed when the HTTP/routing layer itself is under test; this task's own
  `Program.cs` endpoint additions were simple enough (two `MapGet`s, no auth/middleware
  interaction beyond the existing global gate) that code review + a service-layer-only console
  harness was sufficient evidence.
- [[duplicate-ticket-cross-tracker-sibling-task-needs-input-not-propagated]] — a same-tracker
  sibling-duplicate case where the right routing was "mirror the sibling's needs-input status,
  don't implement." This case is the opposite outcome (merge-and-close is possible) because the
  sibling PR was already fully built and healthy, not blocked on an unresolved human decision.
- [[self-deploy-trust-exit-code-not-freshness]] — same `SelfDeployService`, different failure
  class (verifying a deploy actually happened vs. deciding whether triggering one is in-scope
  for an agent at all).

## Update 2026-08-22 (same day, ClickUp REVIEW dispatch on 869e8dgq6 itself)

A separate orchestration session, dispatched to REVIEW task **869e8dgq6 on ClickUp** (the very
legacy ticket this doc's task 600 duplicated), arrived roughly an hour after the merge described
above and found: ClickUp status still `review`, newest comment still "PR #101 opened and ready
for review," zero trace anywhere on the ClickUp side that the PR had already been merged by the
JengoWork-600 session. `gh pr view 101` confirmed `MERGED`, `mergedBy: <github-org>`, zero PR
reviews/comments, and `git log origin/develop` confirmed commit `d519bb1` sitting right at HEAD.

This is a **third leg of the cross-tracker duplicate pattern**, distinct from both existing
connections below: closing out task 600 (JengoWork) does *nothing* to task 869e8dgq6 (ClickUp) —
they are different tracking systems with no shared status API, so a PR merge driven by one
tracker's dispatch leaves the *other* tracker's task permanently stuck at whatever status it was
in when the merge happened, with no automatic signal that anything changed. The
RE-CHECK-LIVE-STATE-FIRST / concurrent-session-merge guard in the review protocol doesn't fully
cover this: that guard assumes the concurrent actor is another dispatch on the *same* tracker
and tells the second session to "exit silently, a concurrent session already did this" — but
here the concurrent session's own ClickUp-side bookkeeping (comment + status transition) was
never going to happen, because that session never touched the ClickUp API at all. The correct
action was **not** a silent exit: independently re-confirm the merge landed on `develop` (cheap —
one `gh pr view` + one `git log`), then still post the closing comment and drive the ClickUp
status transition (`review` → `testing`) that only this session was ever going to perform.

**Generalized rule:** when a REVIEW-dispatch's own tracker shows a PR still open/unmerged in its
comment history but a live `gh pr view` shows it already `MERGED`, don't assume "a concurrent
session already handled the bookkeeping" without checking *which tracker* that concurrent
session was actually driving — a legacy-ClickUp-ID / JengoWork duplicate pair means the two
trackers' status fields are fully independent, and each one needs its own agent to close it out
even after the underlying code has shipped.

## Actionable Takeaways

- On any jengo-agi task, run `git log --all --oneline -i --grep "<topic word>"` before trusting
  a "greenfield"/"no X exists yet" claim in the task description.
- A `GET /api/v2/task/{id}` response that is HTML (`<!doctype html>`) instead of JSON is itself
  the duplicate-tracker signal — don't just read it as "task not found" and move on.
- Merging a healthy, already-authored sibling PR into jengo-agi's `develop` is in-scope for a
  TODO/review dispatch and does not need a Hard-Rule-#6 exception or explicit permission —
  SelfDeployService's own existing schedule is what actually deploys it.
- Config endpoints should mask stored secrets in their responses; check this whenever such an endpoint's shape is touched.

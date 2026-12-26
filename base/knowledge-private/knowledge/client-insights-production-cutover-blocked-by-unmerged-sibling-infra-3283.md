---
title: Production cutover task structurally blocked by 3 unmerged sibling infra PRs from the same originating analysis session, discoverable only via KNOWN PROJECT CONTEXT hints and the task's own "Source" line
source: JengoWork task 3283, a client Insights (a client-platform)
type: pattern
date_integrated: 2026-09-11
tags: [a client-insights, production-deploy, dependency-detection, blocked, pre-implementation-gate]
relevance_to_jengo: extends the existing PROSE-DECLARED PREDECESSOR check with a discovery path that doesn't rely on the task's own description naming the predecessor at all
---

# Production cutover task structurally blocked by 3 unmerged sibling infra PRs from the same originating analysis session

## Core Claims

1. Task 3283 ("Production refresh: deploy current version and copy all test data to production")
   is a live, hard-to-reverse, high-blast-radius production data operation (full DB/uploads
   overwrite, URL rewrite incl. serialized data, Cloudflare purge). Its own description contains
   ZERO explicit predecessor language ("blocked by", "depends on", "merge first") — the standard
   PROSE-DECLARED PREDECESSOR check (grep the description for that vocabulary) would find nothing.
2. It IS genuinely blocked. Sibling tasks/PRs from the exact same originating analysis session
   were still open and unmerged at the moment this task was dispatched: one rewriting the deploy
   script's target, one fixing a backup script, and one writing the agreed runbook.
   Running the cutover with the code as it stood on `develop` would have deployed via a script
   with an outdated target and taken a "backup" via a script that produced an empty backup,
   i.e. step 1 of the task's own plan ("full production backup first... as rollback point")
   would not have protected anything.
3. The discovery path that surfaced this was NOT the description, NOT the formal `dependencies`
   array (empty), and NOT a grep for predecessor vocabulary. It was the auto-assembled
   `KNOWN PROJECT CONTEXT` block's "Known gotchas / prior findings" filename list, which included
   knowledge docs on the backup and the runbook — reading those two knowledge docs (already
   written by prior sessions working those sibling tasks) named the shared origin task,
   which led to checking the origin task and the sibling tasks, and confirming the PRs were still open via `gh pr view`.
4. Deployment docs in the repo can also be stale — cross-checking docs against `gh pr view` state, not just
   reading the doc as current, was necessary.

## Key Concepts

- **A task's own "Source: analysis session <ID>" footer line is a predecessor signal in its own
  right**, even with zero explicit blocking language in the body. When several sibling tasks share
  the same source session, treat them as a candidate-dependency cluster and check each one's live
  PR/status before executing anything risky, not just the ones the description happens to name.
- **The KNOWN PROJECT CONTEXT block's knowledge-doc filename list is itself a low-cost dependency
  radar** — a filename containing a different task ID than the one being worked, on the same repo,
  dated the same day, is worth a cheap read even when nothing else points there.
- **ClickUp task status ("review") is not proof the underlying code is safe to build on** — a
  sibling task was at `review`, which the general UPSTREAM-DEPENDENCY protocol treats as terminal-success,
  but its PR was still OPEN/unmerged, meaning `develop`'s actual `deploy-production.py`
  still had the bug. For a live/production-affecting task, always confirm PR merge state
  (`gh pr view --json state,mergedAt`) directly — don't infer "safe" from a ClickUp status label.

## Implications for Jengo

- On any live/high-blast-radius infra task (production deploy, DB overwrite, DNS/URL rewrite,
  cache purge with side effects — the same class the PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE CHECK
  already flags), before executing anything: check the task's own "Source: ..." footer for a
  shared originating session/task ID, and skim the KNOWN PROJECT CONTEXT knowledge-doc filename
  list for same-day, same-repo entries not otherwise referenced. Read any that turn up before
  assuming the task is genuinely standalone.
- For any of those candidate blockers, verify the LIVE PR merge state, not just the ClickUp task
  status — `review`/`testing` can still mean the actual code fix hasn't landed on the base branch.
- This is a confirming case study for the existing PROSE-DECLARED PREDECESSOR check
  (`AgentCoordinator.cs`'s `BuildTodoTaskPrompt`), not a contradiction of it — it extends the
  discovery surface (task footer + KNOWN PROJECT CONTEXT hints) beyond description-body grepping.

## Connections to Existing Knowledge

- Same root migration/analysis event as
  `a client-insights-production-backup-stale-host-plus-vacuous-integrity-check-3286.md` and
  `a client-insights-release-runbook-avoid-inflight-script-rewrite-3287.md` — this doc is the
  third leg of that same 2026-09-11 analysis session (task 3269), from the consuming task's side.

## Actionable Takeaways

- Never execute a live production data/deploy operation on the strength of a task description's
  own narrative ("agreed with the owner", "one-time cutover") alone when cheap, concrete evidence
  (sibling PR state) is available and contradicts readiness. Routing to `blocked` with the
  specific unmerged PRs named is cheap, reversible, and prevents deploying via a known-broken
  script or taking a known-empty backup.
- When several tasks share one "Source: analysis session X" origin, treat merging the
  infra/tooling siblings before the "execute the actual risky action" sibling as the natural
  order — the analysis session itself usually already implies this order even when no formal
  ClickUp dependency was ever wired up.

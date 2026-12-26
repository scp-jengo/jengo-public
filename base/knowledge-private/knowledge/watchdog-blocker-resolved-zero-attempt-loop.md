---
title: Watchdog pattern — task loops purely from legitimate blocker-wait, zero PR/worktree ever exists
source: task 869e8pt0z watchdog session (2026-08-07), SEO God MCP-server ticket
type: pattern
date_integrated: 2026-08-07
tags: [watchdog, orchestration, clickup, loop-threshold, false-positive, blocked-tasks, dependency-chain]
relevance_to_jengo: names a loop-threshold false-positive shape distinct from every A-K pattern in BuildWatchdogPrompt — no PR, no worktree, the task was never actually attempted, it was correctly waiting
---

# Watchdog pattern — task loops purely from legitimate blocker-wait, zero PR/worktree ever exists

## Core Claims

1. `ProcessCount` accumulates across every dispatch regardless of *why* a status changed. A task
   that cycles `backlog → refined → blocked → refined → todo` purely because it correctly waited
   on an external dependency (another ClickUp task/PR) can hit `LoopThreshold` with **zero
   implementation attempts ever made** — no worktree created, no PR opened, nothing to merge or
   fix in code.
2. This is a distinct shape from every lettered pattern (A-K) in `BuildWatchdogPrompt`: F/H/K all
   assume a PR exists; I assumes a worktree exists (even if it died at zero commits). Here
   `gh pr list --search "<taskId>"` returns empty AND `worktrees.pool.md` has no entry — the
   task genuinely never left the refinement/blocked stage.
3. The correct diagnosis is to verify whether the blocker is *actually* resolved now, not to
   assume the last "unblocked" comment is accurate — re-check the blocking task's live ClickUp
   status AND grep the cited code/file directly on the default branch. If confirmed, the fix is a
   **description refresh** (update stale technical notes that assumed the blocker was still
   missing) plus a diagnosis comment, status left as `todo` (real code work still remains, the
   watchdog should not attempt to build the feature itself unless it also matches a STEP 2 quick
   win). If the blocker turns out still-not-actually-shipped despite the comment claiming so,
   that's a genuine `blocked` case (STEP 4.C) instead.

## Key Concepts

- **Dependency-chain refinement loop**: ClickUp tickets in this backlog are frequently written
  with an explicit `depends on <taskId>` note during refinement (see
  `refinement-verify-vault-before-trusting-tickets-no-credentials-claim` for the sibling pattern
  of unverified ticket claims generally). Each poll of the blocking task (still `todo`/`review`
  → re-park at `blocked`; ships → move back to `refined`/`todo`) is a *correct*, cheap action
  individually, but the orchestrator's flat dispatch counter has no concept of "waiting on X" as
  a non-loop state — it looks identical to a genuinely stuck task from the counter's point of
  view alone.
- Compare/contrast with `single-review-round-trip-hits-loop-threshold.md` (loop trips on a
  *healthy PR review cycle*) and `oversized-task-scope-silent-session-death.md` (loop trips
  because implementation silently died) — this is the third leg: **loop trips before
  implementation ever starts**, because the wait itself was legitimate.

## Architecture / Mechanism

Detection sequence used this session (task 869e8pt0z, "Add SEO God MCP server"):
1. Read full comment history — found a clean linear story: refined (2026-07-23, depends on
   869e8prdh) → blocked (2026-07-31, blocker still `todo`, no code exists) → the owner asks "what
   do you suggest?" → refined again (2026-08-06, blocker now shipped, spec rewritten, follow-up
   IDOR gap split into 869eecg8j).
2. `gh pr list --repo owner/seo-god --state all --search "869e8pt0z"` → empty. Checked
   `worktrees.pool.md` → no entry. Confirms zero implementation attempts ever happened — this
   task's entire history is administrative/refinement comments only.
3. Did NOT trust the "blocker shipped" claim on its own — fetched task 869e8prdh's live status
   (`testing` = merged) AND grepped `origin/develop` for the specific file it claimed existed
   (`ApiKeyAuthenticationHandler.cs` — found it). Also independently verified the linked
   follow-up (869eecg8j → PR #641) and a related PR #642 were both merged, and read the actual
   controller code to confirm the ownership-check behavior described in the task's own technical
   notes was now true (it was — `GetWebsiteAsync` helper in `SEOGodControllerBase` filters by
   caller).
4. Since both blockers were confirmed genuinely resolved, rewrote the task description's
   "Technical notes" section to remove the now-stale instruction ("add an explicit belongs-to-
   caller check") and replace it with the current reality (endpoints already ownership-scoped,
   call them directly). Left status at `todo`. Posted one comment explaining the loop's real
   cause and confirming readiness.

## Implications for Jengo

1. When STEP 1.6/1.6a both come back empty (no worktree, no PR) for a task that has looped
   several times, don't default to STEP 2.I's oversized-scope diagnosis — that pattern requires
   evidence of a *started and died* session (a worktree at zero commits ahead of base). Check the
   comment history shape first: pure refined/blocked/refined cycling with no worktree at all
   means the task was never dispatched to implementation in the first place; the loop is a
   counting artifact of correct dependency-waiting, not a scope problem.
2. Never trust a stale "blocker X shipped" claim without independent verification — the claim
   itself could be wrong (blocker task moved back to `todo` after a QA bounce, or the referenced
   file was reverted). The verification cost (one ClickUp GET + one `git grep` on
   `origin/<default-branch>`) is cheap relative to sending a still-blocked task back to an
   implementer who wastes a session re-discovering the same blocker.
3. A task's own "Technical notes" section can go stale the moment its cited blocker/IDOR-gap
   ships — a description written *while* waiting on a fix will describe workarounds that are no
   longer necessary once that fix lands. Refreshing the description is itself a legitimate
   watchdog remediation (STEP 4.A), not scope creep, when it removes now-incorrect guidance that
   would otherwise mislead the next implementer into re-solving an already-solved problem.

## Connections to Existing Knowledge

- [[seo-god-mcp-refinement-ownership-scoping]] — the same task's earlier refinement session;
  that doc covers the security/architecture content (API-key auth reuse, the IDOR gap and its
  fix), this doc covers the orchestration/loop-counter mechanics of why the ticket kept
  re-triggering watchdog despite the underlying work being sound.
- [[single-review-round-trip-hits-loop-threshold]] — sibling false-positive pattern, different
  trigger condition (healthy PR review cycle vs. healthy blocker-wait cycle).
- [[oversized-task-scope-silent-session-death]] — the pattern this could be mistaken for; the
  distinguishing check is whether a worktree was ever created at all.

## Actionable Takeaways

- On a looping task with no PR and no worktree, read the comment timeline for a
  refined/blocked/refined shape before assuming a scope or logic bug — it may simply mean the
  task never got a real implementation attempt.
- Always independently re-verify a comment's "blocker X is now shipped" claim (live status GET +
  grep the cited file on the default branch) before trusting it to unblock the loop diagnosis.
- Refreshing a stale "Technical notes" section to match current repo reality is a valid STEP 4.A
  fix even when the original description wasn't ambiguous — it can simply be outdated.

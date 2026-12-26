---
title: An agent dedup check restricted to a subset of "open" statuses re-files closed-looking-but-still-live findings
source: JengoWork task 1028 (jengo-agi), 2026-08-30
type: discovery
date_integrated: 2026-08-30
tags: [dedup, jengowork-status-model, agent-prompt-design, mission-prompt, recurring-audit-agent]
relevance_to_jengo: SeoVisibilityAgentService is one of several always-on recurring agents (security-scan worker, WhatsApp Bridge Guardian, this one) whose "did I already file this?" check lives entirely in a text mission prompt handed to a spawned Claude subprocess, not in typed code. The same class of bug can recur in any of them.
---

# Agent dedup check must enumerate every non-terminal status, not a hardcoded subset

## Core Claims

1. `SeoVisibilityAgentService.BuildMission()` told its spawned Claude subprocess to dedup
   findings via `GET /api/v2/list/{listId}/task?statuses[]=todo&statuses[]=backlog` — if no
   task in EXACTLY those two statuses matched, the finding was treated as new/closed and
   re-filed.
2. JengoWork boards commonly carry 12+ custom statuses (backlog, needs input, refined,
   someday, planned, blocked, todo, busy, feedback, review, testing, acceptance, done,
   obsolete, archive). Only `done`/`closed`/`obsolete`/`archive` are the human-only terminal
   lane; everything else is a live, still-tracked state.
3. A finding whose earlier ticket had progressed to `blocked`, `feedback`, `needs input`,
   `review`, or `testing` looked "not found" to the todo/backlog-only query and got re-filed
   as a brand-new (often "regression"/"Nth+ occurrence") ticket almost every scheduled run.
4. Confirmed live: ~25 duplicate tickets across 5 distinct findings (a WAF/ModSecurity
   AI-crawler block, and a missing Review/AggregateRating schema gap repeated per-site across
   4 different sites) — one finding re-filed as many as 20 times over the audit's 20 runs.
5. This produces a DIFFERENT failure signature than a genuine regression (fixed, verified,
   then broke again): the finding was never actually closed at all, just repeatedly
   re-discovered by a status-filter blind spot. A sibling task (JengoWork #960, "Regression
   Escalation: auto-reopen + escalate checks that get closed without the underlying fix
   shipping") had been diagnosing this exact volume of repeat-filing as the regression
   pattern; the real mechanism here is closer to "never closed" than "closed then reverted" —
   worth checking which one actually explains a given repeat-filing task before designing a
   fix around the wrong mechanism.

## Key Concepts

- **Terminal vs. live status**: on this task tracker, "terminal" (agent-cannot-set,
  human-closes-it) is a fixed 4-status set (`done`, `closed`, `obsolete`, `archive`) that does
  NOT correspond to any `type` field the API exposes per-status (`GET /list/{id}` returns
  `type: "custom"` for every status uniformly — there is no machine-readable open/closed flag
  to introspect). The distinction has to be hardcoded into whatever consumes it.
- **Mission-prompt-as-code**: for agents that run as a spawned Claude subprocess driven by a
  hand-written English mission string (not typed C#), a "query filter" bug is really a prompt
  bug — the fix is editing prose, and the only test coverage available is a clean build (no
  unit-testable logic) plus manually re-deriving what the new prose actually instructs.

## Architecture / Mechanism

`SeoVisibilityAgentService` runs on an interval, spawns a one-shot `claude --print` session via
a PowerShell wrapper, and hands it a mission string (`BuildMission()`) plus a per-run status
report (`BuildStatusReport()`). The DEDUPLICATION section of that mission string is the entire
"has this already been found" check — there is no code-side dedup at all, it's delegated whole
to the subprocess's own judgment based on what the mission tells it to query.

## Implications for Jengo

- Any recurring/always-on agent whose dedup or already-tracked check is expressed as API-call
  instructions inside a mission prompt (not real typed code) needs that filter enumerated
  explicitly against the FULL status set of the board it targets, not a plausible-looking
  subset like `todo,backlog`. Grep other `BuildMission()`/similar mission-string builders
  (security-scan worker, WhatsApp Bridge Guardian) for the same `statuses[]=` pattern.
- Don't drop the `statuses[]` filter entirely to "just see everything" — the JengoWork task-list
  endpoint hard-caps page size at ~100 rows regardless of the `limit` query param (confirmed:
  `?limit=200` still returned exactly 100), so including terminal-status (`done`) tasks in an
  unfiltered query burns page budget that could push genuinely live tasks off the first page on
  a board with 100+ tasks. Enumerating every non-terminal status explicitly keeps `done` noise
  out of that cap.
- Before diagnosing a "keeps regressing" pattern as fixed-then-broke-again, check whether it's
  actually never-closed-plus-blind-spot-rediscovery instead — the fix (correct a dedup filter)
  is completely different from the fix for a real regression (add a post-close verification
  re-check, which is what #960 itself proposes).

## Connections to Existing Knowledge

- `jengo-agi-seo-visibility-pr-opened-against-stale-decoy-repo-674.md` — same service, different
  failure mode (PR-target confusion, not dedup).
- `jengowork-board6-sibling-scope-dedup-and-dangling-obsolete-instruction-875.md` — a related
  but distinct dedup-scope gap on a different board.
- `jengowork-testing-status-server-blocked-review-is-ceiling.md` /
  `jengowork-agent-testing-lane-gate-blocks-status-put-globally.md` — the authoritative source
  for which statuses are agent-settable (everything except done/closed/obsolete/archive), used
  here to decide the consolidation pass could mark duplicates `blocked` but not close them.

## Actionable Takeaways

- Fixed: jengo-agi PR #128 — `BuildMission()`'s DEDUPLICATION section now enumerates all 12
  non-terminal statuses explicitly in `statuses[]=`.
- Not done (needs a human pass, terminal statuses are human-only): actually closing the ~25
  consolidated duplicate tickets. Marked the 15 not-yet-labeled ones `blocked` + linked to
  their cluster's primary ticket as groundwork.
- Worth a periodic audit: grep every `BuildMission()`-style prompt in jengo-agi for
  `statuses[]=` and confirm none of them hardcode a stale/partial status subset.

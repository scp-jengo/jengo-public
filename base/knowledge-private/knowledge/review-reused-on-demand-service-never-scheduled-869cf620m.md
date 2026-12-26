# Review check: reused on-demand-only service, but the new AC explicitly required scheduled/automatic behavior

Task 869cf620m (SEO God, PR #622 — Google Search Console dashboard + rank tracking), reviewed 2026-08-03.

## The pattern

A task's Definition of Done names an explicit *automation* requirement (e.g. "Hangfire daily
job: fetch latest data + update tracked keywords"). The implementer, correctly avoiding
duplicate infrastructure, discovers a pre-existing service/entity pair that already does the
domain logic (rank checking, in this case) and wires the new feature's UI straight to it instead
of building a parallel one. This is the *right* call architecturally — but the pre-existing
service was originally built for a different consumption pattern (a manual "Check Rankings"
button on another page), not for the new feature's explicit "keep this fresh automatically"
requirement. Reusing the service without checking *how it gets invoked* silently drops the
automation half of the AC: the new UI surface renders correctly, the manual trigger still works
if a user happens to find it, but nothing keeps the data fresh over time by itself.

Concretely: `KeywordTracker.tsx` (new file, new `/search-console` dashboard) reads from
`GET /api/websites/{id}/keyword-rankings` and `.../history` — a pre-existing controller backed
by `KeywordRankingService.CheckRankingsAsync`. That method is real, well-built, and even already
prefers live GSC data over a DuckDuckGo scrape fallback. But grepping every
`RecurringJob.AddOrUpdate<...>()` call site in `Program.cs` showed `KeywordRankingService` is
never one of them — the only caller is a manual POST from a *different, unlinked* page's
"Check Rankings" button (`KeywordRankingsPage.tsx`). The daily job that *does* exist
(`GscIngestionWorker`) ingests a completely different table (`GscMetric`, date-level only) and
never touches `MonitoredKeyword`/`KeywordRanking`. Net effect: the sparkline history the task
explicitly asked to auto-populate never accumulates unless a user manually finds the old page
and repeatedly clicks a button — the automated tracking promise in the task's own Impact section
is unmet, even though every other AC item (OAuth, dashboard, charts, breakdowns, comparison,
pagination/sort) was implemented correctly and fully tested (457/457 backend, 38/38 frontend,
clean build).

## How to catch it in review

1. When a task's spec names an explicit scheduling/automation requirement ("daily job",
   "keeps X fresh", "recurring", "background refresh"), find the actual mechanism the PR wires
   the *feature* to, then check whether THAT mechanism — not some other same-named or
   adjacent-looking job — is the one that's scheduled.
2. `grep -rn "RecurringJob.AddOrUpdate" Program.cs` (or the framework's scheduler-registration
   call) and check the class name against the service the new feature's data actually flows
   through. A daily job existing *somewhere nearby* in the same feature area (e.g.
   `GscIngestionWorker` already running daily for GSC data) is not evidence the *specific*
   consumer the PR added is included — verify by table/entity, not by "a cron job runs daily
   for this general area."
3. A green test suite doesn't catch this class of gap: unit tests exercise
   `CheckRankingsAsync` directly or through its manual endpoint, never asking "what schedules
   this in production."

## Relationship to existing checks

This is a sibling of [[a client-platform-scalar-snapshot-third-recurrence-datastatus]] (reusing
an existing whitelist/snapshot for a new purpose without re-auditing its coverage) and the
BACKEND-FLAG-UNCONSUMED-BY-FRONTEND check (a backend fix whose consumer was never wired) — same
underlying failure mode (trusting a pre-existing mechanism's *coverage* without checking it
against the new feature's *specific* explicit requirement), but the surface here is scheduling/
automation rather than a data field or a whitelist array.

## Outcome

Reviewed PR #622: CHANGES REQUESTED, single well-scoped fix (register a recurring job for
`KeywordRankingService.CheckRankingsAsync`, same registration pattern as `GscIngestionWorker` in
`Program.cs`). Everything else in the PR was independently re-verified (fresh local build + full
test run against the worktree at the PR's exact HEAD SHA, not just re-reading commit-message
claims) and is solid.

# SEO God 5677 - Search Console metrics into the SEO Guard hook (refined 2026-10-16)

Refinement of JengoWork board 5 task 5677, a deferred follow-up of task 5014 (SEO Guard, PR #898).
Status at the end of the session: `refined`, value 8 / effort 8 / urgency 3 / risk 20 / intent_confidence 70.

## What the ticket got wrong

- Ticket says "SeoGuardMetric entity and SeoGuardController already exist on develop after PR #898".
  They do not: PR #898 (`feature/5014-seo-guard` -> develop) was still OPEN and MERGEABLE, updated the
  same day (its second migration `20261016170405_AddSeoGuardMetricsAndLinkThresholds` is dated today).
  `git ls-tree origin/develop` has zero SeoGuard files. Handled as a HARD PREDECESSOR (first Done-when
  checkbox + Technical notes), task stays `refined`, not `needs input`. Task 5014 itself sits at `review`.
- Checking the PR state needed the owner vault PAT: the ambient `gh` is <ambient-account> and
  the <ci-account> token from `git credential fill` both answer "Could not resolve to a Repository" for
  `owner/seo-god`. `python vault-api.py credential <project> <id> --reason "..."` (project id FIRST, then
  credential id; `--reason` is accepted) returns the PAT; use it as `GH_TOKEN=... gh pr view 898 --repo ...`.

## What the Search Console integration can and cannot do

- `GscMetric` = one row per website per day: impressions, clicks, IndexedPages (distinct pages), AvgPosition.
  Site-level only, no per-URL data stored.
- BUT `GscIngestionWorker.FetchSearchAnalyticsAsync` already calls Search Analytics with
  `dimensions: [date, page]` (paged at 25000) and then aggregates the page dimension away. So per-URL
  numbers are already one call away; no new kind of query. `BrandSignalService` duplicates the same
  token-refresh + HTTP plumbing with `[date, query]` - a third copy would be the wrong move, so the spec
  says to extract a small injectable Search Analytics client (also what makes "fake Search Console
  responses" possible in tests; the existing worker has no HTTP-level tests, only a pure helper test).
- Search Analytics has NO index status. The repo's own convention (`UpdateSprintIndexationAsync`) treats
  "had impressions in the trailing 28 days" as indexed; the spec reuses that as `indexing` = 1/0.
  Real index status = URL Inspection API (per-URL calls, daily quota) = separate follow-up.
- GSC omits zero-impression pages entirely, so "no row" = 0 impressions; spec stores 0/0/0 for evaluated
  pages with no row (useful for judging NOINDEX decisions) and notes the risk that a URL-normalization
  mismatch looks the same as a true zero - hence the tests pin trailing slash / host / scheme / fragment.

## Spec decisions worth knowing before implementing

- Window: trailing 28 days ending today-3 (3-day reporting lag, same convention as `GscImpressionsLast28Days`).
- One value per page per metric per run; `ObservedAtUtc` = window end date so a rerun can dedupe on
  (WebsiteId, ExternalId, Metric, Source="gsc", ObservedAtUtc). `SeoGuardMetrics` is append-only with only a
  non-unique index on those columns, so a Hangfire retry would otherwise duplicate rows.
- Skip rule is structural: iterate latest `SeoGuardEvaluation` per ExternalId, never GSC rows; a GSC page
  that matches no evaluation is ignored. The hook endpoint's 404-if-never-evaluated rule is the same rule.
- Schedule after the 03:17 `gsc-ingestion-daily` and 03:32 `keyword-tracker-daily` jobs (e.g. 03:47 UTC);
  both reuse the same refreshed token on the Website row.
- coverage / engagement / conversion stay caller-pushed (not available from Search Console).
- Test models: `SeoGuardServiceSqliteTests` (SQLite in-memory, real unique-index semantics) in
  `backend/tests/SEOGod.Tests.Unit/Guard/` on the PR branch.

## Session traps

- Description landed at exactly 2485 chars (the cap) after three trim passes; draft in Python with the
  length/ASCII assert writing to stderr and `BODY=$(...) && [ -n "$BODY" ] && ... | curl --data-binary @-`.
- The local `jengo-knowledge-private` clone was dirty and 604 ahead / 1183 behind origin, and its
  `session-counter.txt` (6149) was stale vs origin (6478): push knowledge from a scratch clone and read the
  counter from origin, not from the local working copy.

See also: `seo-god-5515-faq-rendered-twice-footer-fallback-inline-dedupe-exists-client-only-scoped-ob-probe-fix.md`
(same repo, same board), skill pitfall on self-citing "already shipped" claims (task 1008).

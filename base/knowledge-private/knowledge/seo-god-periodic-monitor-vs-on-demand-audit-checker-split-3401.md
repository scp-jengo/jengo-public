---
name: seo-god-periodic-monitor-vs-on-demand-audit-checker-split-3401
description: SEO God has two separate architectures for "detect a site problem" tasks - on-demand IAuditChecker vs periodic Background+Hangfire monitor - and SEOAlert has no severity field; reference for refining/implementing any "periodically check X and alert" ticket
metadata:
  type: project
---

Verified 2026-09-14 while refining JengoWork task 3401 (robots.txt integrity monitor - detect a
CDN/WAF caching its own bot-challenge page as robots.txt). Repo: `C:\projects\seo-god\backend`.
Extends [[seo-god-audit-checker-architecture-embedding-infra-3374]], which only covers the
on-demand half of this split.

**The split (don't default to IAuditChecker for every "detect X" ticket):**
- `IAuditChecker` (`Services/Audit/Checkers/`) only ever runs inside an on-demand
  `TechnicalAuditService.RunAsync` crawl, triggered by a user/API call
  (`BackgroundJobService.EnqueueTechnicalAudit`). There is no scheduling here at all - if nobody
  runs an audit, a checker never fires, no matter how severe the thing it detects is.
- A ticket that says "periodically"/"keeps checking"/"catches this even if nobody runs an audit"
  needs the OTHER pattern: a plain class (not `IAuditChecker`) registered as its own Hangfire
  `RecurringJob.AddOrUpdate<T>(...)` in `Program.cs` (search `RecurringJob.AddOrUpdate` - cadences
  present range from every 5 min to weekly). Best templates: `HttpsRedirectCheckerService.cs`
  (205 LOC - simplest full shape: per-website loop, own history table, same-day dedup, `SEOAlert`
  only on a healthy->broken transition) and `AiCrawlerAccessMonitorService.cs` (266 LOC - same
  shape plus root-cause classification and cross-site grouping, more than most new tickets need).
- Getting this wrong doesn't crash anything - it silently drops the "periodic"/"automatic" half
  of the AC while every other acceptance criterion still tests green, because unit tests exercise
  the checker/service method directly and never ask "what schedules this in production." See the
  sibling review-side finding [[review-reused-on-demand-service-never-scheduled-869cf620m]] for
  the same failure mode caught in a different SEO God feature.

**SEOAlert has no severity field:**
`SEOAlert` (`Core/Models/SEOAlert.cs`): `WebsiteId, PageId?, AlertType (string), OldValue, NewValue,
TriggeredAt, IsRead, PageTitle?, PageUrl?, Details?` - no `Severity`/`Priority` property at all.
"High severity" is purely a frontend convention: `frontend/src/pages/AlertsPage.tsx`'s
`ALERT_TYPE_META` dict hardcodes a color/icon per `AlertType` string (red for
`AiCrawlerBlocked`/`HttpsEnforcementGap`, yellow for `Freshness`, etc.) - a ticket asking for a
"HIGH-severity alert" is asking for a new `AlertType` entry styled red, not a severity value to
set. (Contrast with the ON-DEMAND side: `IAuditChecker`'s `AuditIssueDraft.Severity` uses a real
`AuditSeverity` enum - `Info/Warning/Critical`, no "High" - but that enum belongs to a completely
different pipeline and never reaches `SEOAlert`.) Also note: `SEOAlertConfig.EmailEnabled` exists
in the DB but is dead - `AlertDetectionService` has two literal `// TODO: Send email` comments
that are never called. Don't assume email delivery works for any `SEOAlert` today.

**Existing WAF-challenge-detection precedent to reuse, not reinvent:**
`Audit/Checkers/AiCrawlerChecker.cs` already has a `CloudflareChallengeMarkers` string array
(`"cf-mitigated", "just a moment", "attention required", "cf-browser-verification", "checking
your browser"`) and `CheckWafBlockingAsync`/`LooksLikeHtmlAppShell` do a second-fetch-and-compare
plus a Content-Type/HTML-body mismatch check - the same shape any new "does this response look
like a real X or a challenge page" ticket needs. `AiCrawlerAccessMonitorService.cs` duplicates the
same marker array for its own periodic use. Neither `"cf-cache-status"` nor `"verifying your
request"` (both from a real live incident, a client project.com 2026-09-14) existed anywhere in the
codebase as of this session - grep confirmed zero hits.

## Actionable takeaways
- Before speccing or implementing any SEO God "detect X, alert if bad" ticket: first decide
  on-demand-only (extend an `IAuditChecker`) vs. genuinely periodic (new `Background` service +
  `RecurringJob`) - the ticket's own wording ("periodically", "catches this automatically") is
  usually the tell.
- For a new periodic monitor, copy `HttpsRedirectCheckerService.cs`'s shape (and its test file)
  rather than the heavier `AiCrawlerAccessMonitorService.cs` unless the new check genuinely needs
  per-bot iteration or root-cause classification.
- "High/Medium/Low severity" language in a SEO God ticket almost always means "which color/`AlertType`
  entry in `AlertsPage.tsx`'s `ALERT_TYPE_META`", not a data field to add - don't propose adding a
  `Severity` column to `SEOAlert` unless the ticket explicitly needs per-alert configurable
  thresholds (which `SEOAlertConfig` already partially supports for `ScoreDrop`).

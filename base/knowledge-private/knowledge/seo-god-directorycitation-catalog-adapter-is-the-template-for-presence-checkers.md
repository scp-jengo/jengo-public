# SEO God: DirectoryCitation's catalog+adapter pattern is the reference architecture for any new "check external platform for business presence" feature

**Context:** task 1450 (Third-Party Review Platform Presence Checker — Trustpilot/G2/Capterra
+ WordPress.org plugin reviews).

## The pattern

SEO God already has a mature, well-tested pattern for "does this business have a
presence/listing on external platform X, and if not, how do we tell the client to go create
one" — built for the Directory & Citation Manager (task 554,
`backend/SEOGod.Services/DirectoryCitation/`):

- **Config-driven catalog** (`DirectoryCatalogOptions` bound from `appsettings.json` →
  `DirectoryCatalog`): each entry is a `{Key, Name, Domain, ClaimUrl, AdapterType}` record.
  Adding/removing/re-pointing a platform is a config edit, not a code change.
- **Adapter interface** (`IDirectoryAdapter` / one method `CheckAsync(definition, identity) ->
  Result`) resolved at runtime by `AdapterType`, registered multiple times under the same DI
  interface (`AddScoped<IDirectoryAdapter, X>()` can be called more than once; the service
  resolves `IEnumerable<IDirectoryAdapter>` and builds a `Dictionary<AdapterType, adapter>`).
  The default `"search"` adapter (`SearchDirectoryAdapter`) does `site:{domain} {business
  name}` via the `WebSearch` package (Bing/Google/DuckDuckGo fallback stack, no API key) and
  matches the first result on the platform's own domain.
- **Tri-state result, never faked**: `Found` / `NotFound` / `CheckFailed` — `CheckFailed` (a
  search egress block, an API error) must NEVER be reported as `NotFound`, since that would
  show a false "you have zero presence" gap to the customer. Every adapter test in this
  codebase has an explicit `_NeverFakesNotFound_When...Throws` case; keep that convention for
  any new adapter.
- **Upsert-per-website-per-platform** service method (`CheckXForWebsiteAsync(websiteId)`):
  each per-website call opens its own DI scope so one website's slow/failing check can't
  corrupt or block another's; the listing row is upserted (unique index on
  `(WebsiteId, XKey)`), never appended.
- **Weekly Hangfire job + on-demand `POST .../check` endpoint** that just enqueues the same
  service method.

## Why this matters for future tasks

The SEO God backlog has a recurring cluster of "presence/citation/mention checker" features —
`DirectoryCitation` (554), `ListicleCitation` (771, closed), `sameAs`/Entity Disambiguation
(998), this task's Review Platform Presence Checker (1450), and likely more to come (GBP
category audit, AI visibility/brand-radar work is adjacent too). **Before designing a new one
of these from scratch, read `DirectoryCitation` first** — cloning its shape (own model +
own config options class + own adapter interface, even when the new feature is NOT literally a
"directory") is faster and more consistent than inventing a new shape, and inherits the
already-hardened `CheckFailed`-never-fakes-`NotFound` discipline for free.

**When NOT to literally extend `DirectoryCitation` itself** (add a new `AdapterType`/catalog
entry to the existing table) vs. **build a parallel module cloned from its shape**: extend the
existing table only when the new checks are structurally identical (same NAP-mismatch
semantics, same per-country catalog). Build a parallel module (this task's `ReviewPlatforms`)
when the semantics differ even slightly — e.g. review platforms are global rather than
per-country, and have no NAP/mismatch concept at all. Forcing a semantically-different feature
into an existing table's columns (nullable NAP-mismatch fields with no real meaning) is worse
than a few hundred lines of near-duplicate but domain-correct boilerplate.

## Reuse

Grep `backend/SEOGod.Services/DirectoryCitation/` for the adapter interface + service +
appsettings section shape before writing a new presence-check feature. See also this task's
own `ReviewPlatforms` module (`backend/SEOGod.Services/ReviewPlatforms/`, PR #843) as a second
worked example of the same shape applied to a different domain.

---
title: "Task 1092 (RSS Feed Discoverability Checker/Fixer): building the generalized audit-engine feature independently of an in-flight site-specific PR, applying the opt-in+has_action guard from day one"
source: "JengoWork task 1092 (board 5, SEO God), TODO session, 2026-08-31"
type: "discovery"
date_integrated: "2026-08-31"
tags: [seo-god, wordpress, feed-links, rss, audit-checker, multi-tenant, shared-plugin, duplicate-tag, task-relationship]
relevance_to_jengo: "First confirmed case where the 'future audit of seo-god's other tag-emission features' recommendation from the canonical/957 and feed-links/1090 docs was actually acted on pre-emptively, breaking what had been a 2x-recurring bug class. Also documents a reusable pattern for building a generalized cross-cutting feature task alongside an in-flight, related, site-specific instance task without blocking on or duplicating it."
---

# Task 1092: generalized feed-discoverability checker, built clean of the 1090/PR#793 duplicate-tag risk

## Core Claims

1. Task 1092 asked for a general "RSS Feed Discoverability Checker/Fixer" platform feature,
   filed the same investigative run as task 1090 (a site-specific fix for example.com,
   PR #793) — two tasks converging on the same underlying gap (a working `/feed/` endpoint with
   no `<link rel="alternate" type="application/rss+xml">` advertising it), one general, one
   site-specific, with **no formal ClickUp dependency link between them**.
2. PR #793 (task 1090, still open/changes-requested at the time 1092 was picked up) already had a
   documented, review-flagged bug: it injects the discovery tags **unconditionally, default-on**,
   which duplicates WordPress core's own native `feed_links()` output on any site where core's tags
   still work (see [[seo-god-shared-plugin-tag-injection-duplicates-native-output-on-other-sites-1090]]).
   That doc's own predecessor ([[seo-god-canonical-toggle-collateral-disabled-plus-wp-core-rel-canonical-duplicate-957]])
   had already predicted this exact recurrence and called for "a future audit of seo-god's other
   tag-emission features against WP-core defaults" — which did NOT happen before 1090/PR#793 shipped
   the same bug class a second time, for a different tag.
3. Rather than building on top of the still-unmerged, still-buggy PR #793 (which would either
   couple this task's fate to another task's open review, or duplicate the exact same wp_head
   injector twice under two different option names), task 1092 was implemented as a fully
   independent, parallel mechanism:
   - New `FeedDiscoverabilityChecker` (IAuditChecker, Indexing category) — live HTML+HTTP detection
     of the gap, following the EXACT existing pattern (`AiCrawlerChecker`/`IndexingChecker`'s
     sitemap-health sub-check) rather than inventing a new one.
   - Fixable via the EXISTING `AuditFixService`/`IWebsiteConnector` "Fix It" plumbing
     (`EnableFeedDiscoveryLinkAsync`), mirroring `EnableViewportMetaTagAsync` exactly — same
     REST-route-per-fix, same NotSupportedException-for-non-WordPress-connectors shape.
   - WordPress-side: new option `seo_god_feed_discovery_link_enabled`, **opt-in, default `false`**
     — copying `seo_god_viewport_tag_enabled`'s pattern (only turned on once a specific site is
     confirmed to need it), NOT PR #793's `seo_god_optimizer_enable_feed_links` (default `true`,
     unconditional).
   - New injector `inject_feed_discovery_link()` guarded by `has_action('wp_head', 'feed_links')`
     from the FIRST commit, not added reactively after a review comment — applying the exact fix
     already prescribed for the 1090/957 bug class before it could recur a third time.
4. The frontend needed ZERO changes — `TechnicalAuditPage.tsx`'s "Fix It" button is already
   generic over any `fixAction` string; only the backend `AuditFixService` switch statement and a
   new WordPress REST route were needed to wire up a brand new fixable issue type end-to-end.
5. The relationship to task 1090/PR #793 was surfaced explicitly (PR body + AGENT_PROGRESS.md +
   ClickUp comment) as something for a HUMAN to reconcile once both are reviewed — not resolved
   unilaterally by touching or closing the other task's PR. Two live, slightly-overlapping
   mechanisms are an acceptable interim state (they use different option names, so neither
   conflicts with the other even if both land) as long as the overlap is named, not hidden.

## Key Concepts

- **A cross-cutting "build the general version" task and a site-specific instance task filed the
  same day are NOT automatically a hard dependency** (formal `dependencies` array was empty, and
  the description used purely informational language — "companion site-level tasks... filed same
  run" — not "gated on"/"blocked by"). The correct read here was: build the general feature
  independently, applying whatever lesson the specific task's own review already surfaced, rather
  than waiting for the specific task to merge or trying to extend its still-open PR.
- **The safest way to avoid a two-mechanisms-collide outcome without touching another task's
  in-flight PR is a NAMING split, not a blocking dependency:** distinct option keys
  (`seo_god_feed_discovery_link_enabled` vs. `seo_god_optimizer_enable_feed_links`) mean both
  mechanisms can exist on `develop` simultaneously without either one's logic having to account
  for the other's existence. This trades a small amount of eventual dead-code cleanup (a human
  decides later which mechanism wins) for zero coupling risk during implementation.
- **The "opt-in default-off, only enabled once a specific site is confirmed to need it via a Fix
  It click" pattern (`seo_god_viewport_tag_enabled`) is structurally safer than "unconditional
  default-on for the whole install base" for any WP-core-overlapping tag class** — it can never
  duplicate a working native tag on a site that was never audited/never had the issue, because it
  never activates without an explicit trigger tied to a confirmed-missing check. This is a general
  reusable design default whenever a new tag-emission feature might collide with a WP-core default,
  not specific to feed links.

## Architecture / Mechanism

`FeedDiscoverabilityChecker.CheckAsync`: finds the homepage `AuditPageSnapshot`, regex-checks its
HTML for an existing `<link rel="alternate" type="application/(rss|atom)+xml">` tag (attribute-order
agnostic — two separate regexes checked against each matched `<link ...>` tag, not one combined
pattern, since WordPress/browsers don't guarantee attribute order), and only if that tag is absent
does it probe `/feed/` then `/?feed=rss2` for a working feed. Fixable issue → `AuditFixService` →
`IWebsiteConnector.EnableFeedDiscoveryLinkAsync` → WordPress REST `POST /fix/feed-discovery-link` →
`update_option('seo_god_feed_discovery_link_enabled', true)` → `SEO_God_Meta_Tags::inject_meta_tags()`
(same `wp_head` priority-2 entry point every other tag-emission feature uses) calls
`inject_feed_discovery_link()`, itself guarded by `has_action('wp_head', 'feed_links')`.

## Implications for Jengo

- When a task explicitly asks to "generalize" or "build a checker/fixer for" a bug a sibling task
  already fixed one-off, don't assume the sibling's implementation is the right thing to build on
  — check its review state and its own known gaps first (grep recent knowledge docs for the
  sibling task's number). If the sibling has an open, review-flagged design bug, build the general
  version clean rather than inheriting the bug through shared code.
- The `IAuditChecker`/`AuditFixService`/`IWebsiteConnector` pattern in `backend/SEOGod.Services/Audit/`
  is now proven out for a 6th tag-emission fix type (viewport, canonical, AI-crawler-allow, alt-text,
  FAQ-schema-suggestion, sameAs-suggestion, and now feed-discovery-link) — treat it as the default
  scaffold for ANY future "detect X missing on the live site, offer one-click fix" SEO God feature,
  not something to re-derive per task.
- The frontend genuinely needs zero changes for a new fixable audit issue type — confirm this
  assumption (`grep fixAction` in `TechnicalAuditPage.tsx`) before assuming a new checker requires
  frontend work.

## Connections to Existing Knowledge

- [[seo-god-shared-plugin-tag-injection-duplicates-native-output-on-other-sites-1090]] — the bug
  class this task's implementation deliberately avoided reintroducing.
- [[seo-god-canonical-toggle-collateral-disabled-plus-wp-core-rel-canonical-duplicate-957]] — the
  original discovery and the "future audit" recommendation this session is the first confirmed
  case of actually following.

## Actionable Takeaways

- Before building any new seo-god WordPress tag-emission feature, check whether WP core has its own
  default hook for that tag class (title, canonical, feed links, generator, shortlink, RSD,
  wlwmanifest) and default to the opt-in/`has_action`-guarded pattern unless there's a specific
  reason the plugin's version must be authoritative (in which case `remove_action()` the core hook,
  per the canonical/957 precedent).
- When two related ClickUp tasks (a general feature + a specific instance) are both open at once,
  don't force a dependency where none was declared — build independently, name the relationship
  explicitly in the PR/comment, and let a human reconcile which mechanism survives once both are
  reviewed.

---
title: "Reddit presence CHECKER (detect) is agent-buildable; Reddit presence PARTICIPATION (post/engage) is human-only — don't conflate the two"
source: JengoWork task 1517 (SEO God, 2026-09-04), read against task 1513/1515/1514 (example.com board)
type: pattern
date_integrated: 2026-09-04
tags: [reddit, websearch, human-only-gate, seo-god, ai-visibility, task-scoping]
relevance_to_jengo: prevents wrongly routing a legitimately agent-doable detection feature to needs-input based on a same-day sibling insight about a different, human-only ask
---

# Two different "Reddit presence" tasks look similar but are not

## The two task shapes

1. **"Recommend the owner engage/participate on Reddit"** (tasks 1513, 1515, 1514, same
   board, 2026-09-04) — human-only. See
   [[ownernl-reddit-community-presence-human-only-1513]]: authentic community
   participation can't be faked by an agent, and even the read-only "scout specific
   threads to hand the human as starting points" half is blocked because Claude Code's
   own `WebSearch` tool 400s on `allowed_domains: ["reddit.com"]`.

2. **"Build an automated Reddit presence CHECKER"** (task 1517, same board, same day)
   — fully agent-buildable, shipped as PR #846. This is read-only DETECTION: does a
   `site:reddit.com {business name} {domain}` search surface an existing mention? It
   never posts, engages, or fabricates content — it only flags a zero-presence gap and
   links to a pre-filled Reddit search, mirroring the already-merged Third-Party Review
   Platform Presence Checker (task 1450, PR #843) exactly.

## Why they don't share the same blocker

The task-1513 WebSearch limitation is about **Claude Code's own agent-level `WebSearch`
tool** specifically refusing `reddit.com` via its domain allowlist. Task 1517's backend
code never calls that tool at all — it uses the seo-god backend's own
`WebSearch.Providers` namespace (`BingSearchProvider`/`GoogleSearchProvider`/
`DuckDuckGoProvider`, the same three-provider fallback stack `SearchReviewPlatformAdapter`
already uses successfully in production for Trustpilot/G2/Capterra). These are
independent HTTP-level search-engine queries, not a call through Anthropic's own
WebSearch tool — Reddit doesn't block Bing/Google's own crawlers the way it blocks
unofficial scraping, so there is no a priori reason to expect the same 400.

## Lesson for Jengo

When a same-day, same-board sibling task's insight says "X is human-only" for a named
platform, check WHAT KIND of ask it actually diagnosed (participation vs. detection,
posting vs. reading, an account-creation wall vs. an authenticity requirement) before
assuming a differently-shaped task about the same platform inherits the same verdict.
The underlying blocker (Reddit blocks this specific tool's domain allowlist; authentic
participation can't be automated) does not necessarily block a structurally different
ask (read-only presence detection via a different search code path). Conflating the two
here would have wrongly routed a legitimately shippable feature to `needs input`.

See also [[ownernl-reddit-community-presence-human-only-1513]] (the
participation-side finding this doc distinguishes from) and
`seo-god-directorycitation-catalog-adapter-is-the-template-for-presence-checkers.md`
(the general reuse pattern task 1517 followed).

---
title: A corrected wrong premise can mask a second, deeper redundancy
source: ClickUp task 869d7xtkg (Hazina, "implement free-web-search"), 2026-08-03
type: pattern
date_integrated: 2026-08-03
tags: [clickup-refinement, existing-feature-check, needs-input, hazina]
relevance_to_jengo: refinement-skill gap — fixes an over-narrow reading of "the open question is answered, proceed"
---

# A corrected wrong premise can mask a second, deeper redundancy

## Core Claims

1. A ticket bounced to `needs input` for one specific factual gap, then answered and returned to `backlog`, is not guaranteed to have only one open question — the answer can still leave a second, unasked question live.
2. "Does the requested capability already exist in the codebase?" (pitfall #6's boolean-existence check) must be re-run against the *corrected* target, not just against the original (wrong) one — a first-round investigation that only chased the stated gap can miss it entirely.
3. An open PR from a prior attempt passing its own tests is evidence the code it wrote works, not evidence the premise behind writing it was sound.

## Key Concepts

- **Premise correction vs. scope validation.** Answering "what is X" (a factual/identity question) is a different act from answering "do we still need to build a wrapper around X" (a scope/value question). Refinement flows can complete the first and silently skip the second.
- **Redundant fallback.** Two providers that serve the same integration point (here: `SearchProviderFactory`/`CreateAll()`) via different implementations, where the newer one adds cost (external Node/npm dependency) without a clearly stated differentiator.

## Key Relations

- Ticket 869d7xtkg's original body claimed `free-web-search` was an npm package (a Puppeteer Google scraper) — false, confirmed 404 on the registry by a prior PR (#314).
- the owner's `needs input` reply named the real thing: GitHub repo `owner/free-web-search` (Node CLI, DuckDuckGo default + optional Brave/SearXNG).
- Independently, `Hazina.Tools.Services.WebSearch/WebSearch.Providers/DuckDuckGoProvider.cs` — added to `develop` 2026-03-16, two months before the ticket was filed (2026-05-10) — already implements a free, dependency-free, HTML-scraping DuckDuckGo provider, already registered in `SearchProviderFactory.Create()`/`CreateAll()`.
- Both facts are true and non-contradictory, but the second was never surfaced by the `needs input` round, because that round only investigated the first.

## Architecture / Mechanism

`SearchProviderFactory.CreateWithFallback()` exists as a method signature but its body is `// TODO: Implement fallback chain logic` — there is currently NO automatic provider-switch-on-CAPTCHA anywhere in Hazina. `HazinaSearchService.SearchAsync` calls exactly one provider per request. So the ticket's framing ("fallback when GoogleSearchProvider hits CAPTCHAs") describes an aspirational behavior that doesn't exist for ANY provider yet — DuckDuckGoProvider is available to call explicitly, not auto-selected.

## Implications for Jengo

- After answering one open question via a `needs input` round, re-run the FULL existing-feature check against the *newly corrected* fact, not just the original claim. Don't assume the correction closes the investigation.
- When a same-purpose implementation already exists at the exact call site a ticket targets, that is itself grounds for a second `needs input` round (which specific gap does the new thing fill that the existing one doesn't?) — not silent `refined` with the redundancy buried in Technical notes.
- Prior PRs built against a now-corrected premise are not disqualifying — their scaffolding (enum, factory case, test project shape) is often still reusable; only the parts that depended on the wrong premise (here, `require('free-web-search')(...)` instead of shelling out to a CLI) need rework.

## Connections to Existing Knowledge

- Extends pitfall #6 (verify ticket-claimed counts/existence) in `jengo-system-private/skills/clickup-refinement.md` to the "ticket already had one round-trip through needs input" case.
- Sibling to pitfall #142 (full duplicate of a sibling at an advanced status → route to needs input) — same *shape* of finding (redundant existing work), different trigger (here it's the SAME ticket's own dependency, not a sibling ticket).
- New pitfall #186 added to `clickup-refinement.md` documents the reusable rule.

## Actionable Takeaways

- Treat a `needs input`→`backlog` round-trip as "one fact resolved," not "ticket fully re-validated."
- When the corrected fact points at an external repo/package, always check: is there already a native/in-repo implementation serving the same call site? A two-month-old, already-wired feature is easy to miss if the investigation stops at "found the right package."

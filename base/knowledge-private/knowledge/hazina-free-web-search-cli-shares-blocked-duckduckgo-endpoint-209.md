---
title: Hazina FreeWebSearchProvider (free-web-search CLI) doesn't add CAPTCHA resilience by default
source: JengoWork task 209 / ClickUp 869d7xtkg, owner/Hazina PR #314
type: discovery
date_integrated: 2026-08-26
tags: [hazina, web-search, captcha-fallback, duckduckgo, free-web-search]
relevance_to_jengo: prevents shipping a "fallback provider" that silently shares its failure mode with the thing it's meant to fall back from
---

# Hazina FreeWebSearchProvider wraps a CLI whose default backend is the already-blocked endpoint

## Core Claims

1. The `free-web-search` **npm package** the task originally specified does not exist on the
   public registry (404) — it is actually the GitHub repo `owner/free-web-search`, a
   Node CLI (`node run.js search "<query>" -n <count> --json`), not a requirable function.
2. That CLI's **default search backend is DuckDuckGo via HTML scrape**
   (`html.duckduckgo.com/html/`, via `cheerio`) — the exact same endpoint Hazina's own
   `WebSearch.Providers.DuckDuckGoProvider` already hits directly.
3. Confirmed live in production (SEO God's `/api/content-scorer/competitors`, 2026-08-26):
   `DuckDuckGoProvider`'s endpoint is CAPTCHA-blocked from that server's IP.
4. Therefore: vendoring the free-web-search CLI with its default config does **not** add
   resilience against that block — it's a different code path (subprocess + JSON parsing
   instead of direct HTTP), not a different network egress or search backend. A CAPTCHA
   block is IP/behavior-based; two implementations hitting the same origin from the same
   host share the same fate.
5. Real resilience needs the CLI's own **optional** backends: a `BRAVE_SEARCH_API_KEY` env
   var (Brave Search API) or a configured SearXNG instance — both bypass DuckDuckGo
   entirely. Neither is configured anywhere in vault as of this writing.

## Key Relations

- `FreeWebSearchProvider` (C#, spawns the CLI) is-a genuinely separate implementation from
  `DuckDuckGoProvider` (C#, direct HTTP+cheerio-equivalent via AngleSharp) — but both
  ultimately call the same upstream URL under default config, so "genuinely separate
  implementation" ≠ "genuinely separate fallback."
- A CAPTCHA/anti-bot block is a property of (origin, calling IP, request pattern) —
  swapping the client-side implementation that constructs the HTTP call does not change any
  of those three, so it cannot be expected to route around the block on its own.

## Implications for Jengo

When a task's DoD is "add provider X as a CAPTCHA fallback for provider Y," verify that X's
actual network path differs from Y's, not just that X's *code* differs. Grep X's dependency
source for its actual outbound endpoint before assuming a wrapper/CLI/library adds real
resilience — a plausible-sounding "different tool" can still be a thin skin over the exact
same blocked origin.

## Connections to Existing Knowledge

- `seo-god-github-cli-tokens-revoked-pr-creation-blocked.md` — same session's vault
  vault credential fix for `gh` auth, reused here for `owner/Hazina`.

## Actionable Takeaways

- Shipped PR #314 (owner/Hazina) fixes the *mechanical* gap (real CLI, real JSON
  parsing, real one-time-setup docs) and states this limitation explicitly in the PR body
  and the ClickUp comment — genuine resilience is now the owner's call (configure Brave API
  key / SearXNG, or decide the existing `DuckDuckGoProvider` already covers the ask and this
  second provider isn't worth the Node dependency).
- Future "add provider X as fallback for Y" tasks: always check X's actual upstream
  dependency before treating "different provider class" as "different failure mode."

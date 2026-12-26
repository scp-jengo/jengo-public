---
title: Ground-truth UI verification must trace consumer JS, not just the raw data field
source: task 869eapk5e (a client Insights, homepage hero carousel re-verify), 2026-07-28
type: pattern
date_integrated: 2026-07-28
tags: [review-protocol, ground-truth-verification, false-positive, a client-insights, no-browser-tool]
relevance_to_jengo: orchestration review sessions frequently verify "is this live bug real" by
  curling a URL found in a data blob (API response, embedded JSON, DB row) and treating an error
  status as proof of a user-facing bug. This is a category error when the page is rendered by
  client-side JS that doesn't necessarily use that exact field to build what the user sees.
---

# Ground-truth UI verification must trace consumer JS, not just the raw data field

## Core Claims

1. A raw data field returning a 404/error when curled directly is evidence that *field* is broken,
   not evidence that a *feature* consuming similar-looking data is broken — unless the feature is
   confirmed to actually read that specific field at render time.
2. When a component has multiple candidate data sources for the same visual slot (here: a
   family-level "default image" field `def.s`/`def.l`, and a list of per-item images
   `items[].s`/`items[].l`), the rendering JS's *selection logic* (filters, fallback order)
   determines which one is live — reading the data alone cannot answer this.
3. A prior "verification" session's own conclusion is exactly as much a claim-to-falsify as a
   prior "implementation" session's claim of completion. Anti-sycophancy applies to the review of
   verification work, not just the review of code diffs.

## Key Concepts

- **`bi-hero-cinema`** — a client Insights' homepage hero carousel component. Server-renders N
  frames, one per named vehicle-family "era", cycling every `data-hero-interval` seconds.
- **`bi-hero-feature-pools`** — a `<script type="application/json">` data island embedded in the
  page, one entry per family: `{def: {t,d,u,s,l}, items: [{t,u,d,s,l}, ...]}`. `def` is the
  family's own representative image; `items` are individual model photos within that family.
- **`pickFeature(frameIdx, excludeUrl)`** (theme `assets/js/main.js`) — the actual selection logic:
  filters `items` to `withPhoto = pool.filter(p => !!p.l)`, and returns a random pick from
  `withPhoto`. It falls back to `entry.def` **only when `withPhoto.length === 0`** — i.e. only when
  *every* item in that family's entire subtree lacks a photo.

## Key Relations

- `def.s`/`def.l` broken (404) does NOT imply the carousel frame is broken → the carousel only
  displays `def` when the family's item pool is 100% photo-less, which is a separate, checkable
  fact (parse the JSON, count `items` with `.l` truthy vs total).
- Server-rendered initial HTML already reflects the same selection bias (the first frame's image
  is the "server-rendered pick", per the JS comment) — so a plain `curl` of the homepage (no JS
  execution needed) is sufficient ground truth here, AS LONG AS you check the actually-rendered
  `.bi-hero-cinema__frame` element's `style` attribute, not the raw JSON island.

## Architecture / Mechanism

1. Fetch the family's JSON entry: `{def: {...broken path...}, items: [18 items, all with `.l`]}`.
2. `pickFeature` filters `items` to those with a photo → non-empty (18/18 here) → `def` is never
   reached.
3. The rendered `<div class="bi-hero-cinema__frame" ... style="--bi-hero-img-800:url('...')">` for
   that family therefore always shows one of the 18 working item photos, never the family's own
   broken `def` image.
4. This holds for ALL 5 named families on this page: every family had 100% photo coverage across
   its items (10/10, 17/17, 18/18, 5/5, 20/20), making the broken `def` fallback mathematically
   unreachable for every one of them, confirmed by direct HTTP 200 checks on all 5 rendered images.

## Implications for Jengo

- **Before concluding a "broken image path" bug reproduces live**, when the field lives inside a
  JSON data island or API payload consumed by JS: locate the consumer JS, read its selection logic
  for that field, and check whether the fallback/dead-data condition (here: zero-photo family) is
  actually met by the live data — don't stop at "the URL 404s."
- **A no-browser-tool orchestration session can still do this rigorously** via: (a) parse the raw
  JSON island's `items[]` for coverage math, (b) grep+read the theme/consumer JS for the actual
  selection function, (c) directly curl every currently-rendered image URL (found in the static
  HTML's inline `style` attributes, which reflect the server-rendered pick) to confirm 200. This is
  a real substitute for `Playwright`/browser observation, not just a weaker approximation, when the
  initial render is server-side and the fallback condition is provably unreachable in the data.
- **A prior session's ground-truth *verification* conclusion is a claim to re-falsify on review**,
  same as a PR's own claims. This session corrected a same-day prior verification (which had
  already moved the task to `review` and filed a follow-up ticket) after independently reproducing
  its check and finding it tested the wrong field.

## Connections to Existing Knowledge

- Extends the review protocol's "NO-PR / GROUND-TRUTH VERIFICATION" section (resolve the live data
  store, cheapest-falsification-first, spot-check named entities) with a JS-consumer-tracing step
  specifically for client-rendered UI bugs sourced from a data blob.
- Sibling case to `review-compiled-dist-twin-drift-false-scope-creep.md` (a stale *sibling* field
  causing a false positive about scope) and
  `review-backend-flag-unconsumed-by-frontend-ui-fix-incomplete.md` (the inverse failure mode: a
  backend fix whose flag the frontend never reads) — both are instances of "don't infer the
  user-visible outcome from one layer of the stack without checking how the next layer consumes
  it," just in opposite directions (false-negative here vs. false-positive-fix-claim there).

## Actionable Takeaways

- When a ClickUp ground-truth check involves a JS-rendered page and a specific data field is named
  as broken, always ask: "does the actual render path even use this field, or could a fallback/
  sibling field be what's live?" — then verify the selection logic, not just the field's own HTTP
  status.
- Corrected 869eapk5e → `testing` (5/5 real photos confirmed live) and follow-up 869eapvta →
  `needs input` (premise corrected; the broken `def` data is real but inert, a cleanup question for
  a human, not an active bug) — see reflection log entry same date for the full session trace.

## Addendum (same day, round 3 — don't stop at one consumer)

The conclusion above was correct for the homepage carousel specifically, but incomplete as a
general claim about the flagged field (`featured_image_url` WP term meta). A follow-up PR (#720)
initially hardened only the homepage's 2 reads of that field, framing it as "inert today, pure
hardening" — but a `git grep` for the same meta key found 5 more read sites across 3 other WordPress
templates (`taxonomy-bcc_category.php` ×4, `single-bcc_type.php`, `page-search.php`), none of which
have the carousel's photo-preference fallback in front of it. One of them (`taxonomy-bcc_category.php`'s
category hero background) turned out to be genuinely, currently, live-broken — confirmed by fetching
the actual category archive page and finding the broken path rendered directly into an inline
`background-image` style.

**Generalized lesson:** proving one consumer of a flagged data field is inert (via the JS/PHP tracing
method above) does not prove the field itself is dead data — a shared field can be safely
fallback-guarded in one template and directly, unguarded-ly rendered in another. Before closing out a
"this field turned out to be harmless" finding, grep the whole codebase for every read site of that
same field/meta-key, not just the one the original bug report named.

---
title: Shallow top-level @type JSON-LD scan produces false "missing schema" re-files
source: JengoWork board 1, task 993 (a client project.com), lineage 927 -> 941 -> 952 -> 993
type: discovery
date_integrated: 2026-08-30
tags: [seo, json-ld, schema.org, false-negative, a client project, verification-methodology]
relevance_to_jengo: explains a recurring class of re-file where an already-shipped, already-verified fix keeps getting re-flagged as "still missing" — the site is fine, the checker is shallow
---

# Shallow top-level @type JSON-LD scan produces false "missing schema" re-files

## Core Claims
1. Task 952 (a client project.com) shipped real Review/AggregateRating schema.org markup on 2026-08-29, verified live at the time.
2. Task 993, filed the next day, claimed "zero Review or AggregateRating @type anywhere" based on "python json.loads parse of all JSON-LD blocks."
3. Live re-verification (both cache-busted origin fetch and bare cached fetch) on 2026-08-30 showed the Review/AggregateRating markup fully present and unchanged.
4. The markup is valid but structured as NESTED properties (`review: [...]`, `aggregateRating: {...}`) inside the homepage's `Organization` JSON-LD node — not as separate top-level `@type: "Review"` / `@type: "AggregateRating"` blocks.
5. A scan that only reads each JSON-LD `<script>` block's own top-level `@type` key (i.e. `json.loads(block)['@type']` without recursing into properties) will report "no Review/AggregateRating @type" even when the markup is present, valid, and Google-supported.

## Key Concepts
- **Nested vs. top-level schema.org markup:** schema.org explicitly allows `Organization.review` (array of `Review`) and `Organization.aggregateRating` (an `AggregateRating`) as properties of the Organization node itself, rather than requiring a separate sibling JSON-LD block. Both patterns are valid and both are picked up by Google's structured data testing tools.
- **Shallow @type scan:** a verification script that walks only `data.get('@type')` per top-level JSON-LD block/array item, never recursing into nested dict/list values, will structurally miss any `@type` that lives one or more levels deeper.

## Key Relations
- A shallow top-level-only scan CAUSES false-negative "schema missing" re-files on any Organization/LocalBusiness that nests its Review/AggregateRating rather than emitting them as separate blocks.
- This is a DIFFERENT failure mode than the already-documented Cloudflare cache staleness issue on this same site ([[a client project-cloudflare-cache-masks-shipped-fixes-979]]) — cache staleness serves genuinely OLD HTML; this bug misreads CURRENT, CORRECT HTML.

## Architecture / Mechanism
Correct recursive check (what actually proves presence/absence):
```python
def walk(obj, path='root'):
    found = []
    if isinstance(obj, dict):
        t = obj.get('@type')
        if t:
            found.append((path, t))
        for k, v in obj.items():
            found.extend(walk(v, path + '.' + k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            found.extend(walk(v, path + f'[{i}]'))
    return found
```
Running this over a client project.com's homepage JSON-LD surfaces `root.review[0] => Review`, `root.review[1] => Review`, `root.aggregateRating => AggregateRating` inside the second `Organization` block — invisible to a top-level-only scan.

## Implications for Jengo
- Before re-filing or trusting any "schema type X is missing" diagnosis (self-generated or from an external re-file description), verify with a RECURSIVE @type walk, not a top-level-only one — a block's own `@type` says nothing about what's nested inside it.
- Whatever process generates these a client project.com re-files (927/941/952/993 lineage) should have this recursive check applied before firing a new ticket, or it will keep re-filing this exact false positive indefinitely, just like the Cloudflare-cache class of re-file already does.
- When resolving a "still missing X schema" task, ALWAYS do both a cache-busted fetch AND check nested @type paths, not just top-level ones — two independent false-negative mechanisms exist on this one site already.

## Connections to Existing Knowledge
- [[a client project-cloudflare-cache-masks-shipped-fixes-979]] — sibling false-negative mechanism (stale cache) on the same site/lineage.
- [[human-override-testimonial-content-resolves-fabrication-needs-input-loop-952]] — the original 952 resolution this task re-verified as still intact.

## Actionable Takeaways
- Any future "JSON-LD schema missing" verification (on this project or others) should use a recursive @type walk by default, not a single-level block scan.
- Routed task 993 straight to `testing` with no re-implementation — same convention as the 952 resolution and the 979/995 cache-masking re-files.

---
title: A new top-level SPA route can be misread as a tenant slug unless it is added to the known-routes allowlist
type: pattern
tags: [react-router, multi-tenant, routing, verification]
---

# New top-level route breaks under direct navigation unless allow-listed

## Core claims

1. A frontend helper infers a multi-tenant subpath (`/<tenant>/...` hosting) by reading the first path segment after the build base URL and treating it as a tenant slug unless it is in a hardcoded set of known routes.
2. Any new top-level `<Route path="/x">` that is not also added to that set gets its segment misread as a tenant slug. The router basename then swallows the whole path, the remaining pathname resolves to empty, and the catch-all landing route renders. The wrong page appears silently, with no console error.
3. It only breaks direct navigation, hard refresh and bookmarked URLs. A client-side link click from an already loaded page still works, because the slug and basename are computed once at module load from the original page's path. So casual click-through testing misses it.

## Rules

- When adding a top-level route, grep for the known-routes allowlist and add the new first segment.
- Verify new top-level routes with a direct `page.goto()` to the full URL, not only a click-through from the landing page. The two exercise different code paths.
- In the observed case the bug was caught only because the verification gate used direct navigation.

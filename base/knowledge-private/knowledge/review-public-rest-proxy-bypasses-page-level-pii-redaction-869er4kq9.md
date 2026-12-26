---
title: Public REST API proxy silently bypasses a page-level PII redaction fix
source: task 869er4kq9 (tiered visibility on a detail page), review
type: pattern
date_integrated: 2026-08-28
tags: [code-review, parallel-implementation-path, pii, wordpress, rest-api]
relevance_to_jengo: extends the existing PARALLEL-IMPLEMENTATION-PATH-UNGATED review
  check with a new, cheap-to-grep concrete instance class: a public,
  unauthenticated REST endpoint that duplicates a field a same-session PR is
  actively gating on a page render path.
---

## What happened

A task asked for tiered visibility on a record detail page: some text should show less to
anonymous/free visitors, and one personally identifying field (a current owner's identity)
must always be hidden from non-admin, non-paying visitors.

The PR implemented this correctly and thoroughly on the page itself: a visitor-tier helper,
truncation for long text, capping and stripping for the sensitive field, and a matching fix to
the page's embedded JSON `<script>` tag (which had previously let an anonymous visitor read the
unredacted data via View Source even though the rendered HTML hid it). Independently re-verified
on a fresh merge: lint clean, the PR's own smoke test passing, type check and unit tests clean,
build clean.

Despite all of that, the sensitive field was still trivially retrievable by anyone: a **public**
REST route (no permission check) read the exact same stored meta key with no tier check. It was
not dead code; it was the live data source for a form on another page. One request to a
permanently public JSON endpoint defeated the feature the PR existed to ship.

## Why this is easy to miss

- The PR's diff never touches the REST route file, so a diff-only review has no reason to open it.
- The PR already fixed a structurally similar leak (the embedded JSON) in the same session, which
  reads as "the leak-hunting instinct was already applied", but that fix only covered the page's
  own two rendering surfaces, not a third, separate REST surface serving the same stored field.
- The route's own code comment describes it as a "public read" proxy, presented as an intentional
  design choice because it also serves non-sensitive fields, so a quick skim reads it as fine
  rather than flagging that sensitive fields ride along on the same public response.

## Generalized check

This is a concrete instance of the existing `PARALLEL-IMPLEMENTATION-PATH-UNGATED` review check
([[review-parallel-implementation-path-ungated-869ebn59q]],
[[review-parallel-implementation-path-ungated-wordpress-pull-869ejayw4]]), narrowed to a cheap
detection recipe for WordPress/PHP codebases with a "theme renders the page, plugin exposes a REST
API" split.

Whenever a PR adds or tightens visibility/PII redaction for a specific data field on a page, grep
the WHOLE repo (not just the diff, not just the theme directory) for the field's own storage key
across every `register_rest_route()` callback and every other page template. A field stored once
but rendered or served from multiple independent surfaces (page HTML, embedded JSON-for-soft-nav,
a public REST proxy, a legacy admin export) needs the SAME gate applied at EVERY surface. An
unauthenticated REST route is often the cheapest surface to exploit, since it needs no page load,
no JS execution and no view-source step.

## Fix applied

Flagged CHANGES REQUESTED rather than merged, with the recommendation to gate the field in the
REST callback behind the same privilege check the PR already introduced for the page. In round 2
the implementer applied exactly that.

Testing extension worth keeping: a REST-route class method (needing post queries, post meta and
request/response objects) can be tested without a WordPress test framework by stubbing the
minimal WP surface, requiring the real file and driving the real code, including minimal stub
classes for the request/response objects. One harness with assertions across all visitor tiers
covered the fix.

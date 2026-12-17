---
title: A public REST route can bypass a page-level privacy fix
type: lesson
tags: [engineering, review, process]
---

# A public REST route can bypass a page-level privacy fix

A task asked for tiered visibility on a record detail page: less text for anonymous visitors, and one personally identifying field (the current owner) hidden from everyone but admins and paying users. The PR did this thoroughly on the page, including the embedded JSON script tag that had leaked the data via View Source. Lint, tests and build were clean. Yet the field remained retrievable: a public REST route with no permission check read the same stored meta key with no tier check, as the data source for a form on another page.

Why it is easy to miss: the diff never touched that route file; the PR had already fixed a similar leak, which reads as "leak-hunting done"; and the route's comment described it as an intentional public read.

Check: when a PR hides or redacts a field on one rendering surface, search the whole codebase for every other reader of the same stored key (REST routes, AJAX handlers, exports, feeds, search indexes) and confirm each applies the same rule. Treat "public read" proxies that carry sensitive fields along as suspect.

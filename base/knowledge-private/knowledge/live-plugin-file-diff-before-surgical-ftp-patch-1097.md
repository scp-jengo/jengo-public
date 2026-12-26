---
title: Diff the live file's exact affected region before FTP-patching a drifted WordPress plugin
source: task 1097 (seo-god, example.com Organization JSON-LD logo)
type: pattern
date_integrated: 2026-08-31
tags: [seo-god, wordpress, ftp-deploy, example.com, deploy-drift]
relevance_to_jengo: safe way to hand-deploy a develop fix to a site whose plugin copy
  has drifted from develop, without blindly overwriting the whole file
---

## Context

example.com runs its own copy of the seo-god WordPress plugin, not auto-synced
from the `owner/seo-god` repo's `develop` branch — established in tasks
764/728 ([[ownernl-person-schema-764-pr707-review]]), which found the live
file running plugin v1.1.1, "far behind develop", and hand-deployed a "surgical
two-file patch (person-schema diff only — not the full merged file)".

Task 1097 (add `publisher.logo` to the homepage Organization/WebSite JSON-LD) hit the
same situation: `class-schema-injector.php` needed a fix, and the live copy really
was behind develop (missing the whole multilingual-filter / Person-schema-728 layer:
no `apply_filters('seo_god_schema_headline', ...)`, no `person_schema_enabled()`, no
`get_person_id()`, no `WebSite.author` linking). Blindly overwriting the live file
with the develop version would have shipped all of that undeployed, unreviewed,
untested-on-that-specific-site work bundled into a one-field bugfix — a much bigger
blast radius than the task asked for.

## The technique

1. Fetch the live file via FTP into a throwaway local copy.
2. `diff` the live file against the *pre-patch* base you're diffing your fix from
   (i.e. before your own edit, not `develop` HEAD) — not the post-patch version.
3. If the *specific method(s) your fix touches* are byte-identical between live and
   your pre-patch base (even though the rest of the file has drifted elsewhere), it is
   safe to apply the exact same edit (same find/replace) to the live copy — the diff
   you're about to introduce is provably identical in both places, so there's no risk
   of silently reintroducing a difference the drift was hiding.
4. If the affected method(s) are NOT identical (live has its own drift in the exact
   region you need to change), do not attempt an automatic patch — hand-construct the
   live-specific edit by reading the live version of that method directly, or escalate
   to a human rather than guess.
5. `php -l` the patched copy before upload. Upload only that one file (`ftplib.storbinary`
   over the existing FTP connection — vault entry). Re-fetch the live page's
   rendered JSON-LD afterward (not just the file) to confirm the change actually landed
   and renders correctly — WordPress can cache pages, and a byte-correct file upload
   doesn't guarantee the live HTTP response reflects it immediately.

Confirmed on task 1097: live `get_article_schema()`/`get_website_schema()` were
byte-identical to the develop pre-patch base despite the rest of the file (Person
schema, multilingual filters) being multiple tasks behind. Applied the identical
patch, uploaded, and a fresh homepage fetch showed `WebSite.publisher.logo` serving a
real 512x512 image within seconds — no caching delay observed on this site.

## How to apply

Whenever a task requires a live-deployed fix on example.com (or any other site
running a plugin copy independent of a git-tracked deploy pipeline — check
`AGENT_PROGRESS.md`/task history first for whether the site is known to auto-deploy),
default to this diff-first, method-scoped patch over a full-file overwrite. It keeps
each hand-deploy's blast radius equal to the task's own scope, regardless of how far
the live copy has otherwise drifted from develop.

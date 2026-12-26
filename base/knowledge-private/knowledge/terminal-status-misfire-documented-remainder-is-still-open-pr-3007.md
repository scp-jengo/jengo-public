---
title: Terminal-status-misfire "documented remainder" carve-out must not excuse skipping a real, unreviewed companion PR
source: review of task 3007 ("De-duplicate og:title/twitter:title/og:description tags site-wide"), a client Insights
type: pattern
date_integrated: 2026-09-09
tags: [review, terminal-status-misfire, companion-pr, cross-repo, a client-platform, seo-god, live-status-guard]
relevance_to_jengo: sharpens the REVIEW-dispatch LIVE-STATUS GUARD's terminal-status-misfire branch — the "do not post a comment unless the task has an explicit undocumented remainder" carve-out is about not re-litigating a settled decision, not a license to leave a genuinely half-shipped fix alone just because a prior comment named the gap.
---

# A documented remainder can still be a live, actionable, blocking PR

## The situation

Task 3007 (a client Insights) was dispatched as a REVIEW task. Live status was already
`testing`, not `review` — the standard trigger for the LIVE-STATUS GUARD's
terminal-status-misfire branch ("a prior session already completed the review, merged the
linked PR, and advanced status past review"). The one linked PR named in the most recent
comment (`a client-platform#1342`) was confirmed `MERGED`.

By the letter of the protocol, this is the "exit silently" case: *"do NOT re-review, do NOT
re-post a verdict, do NOT change status ... do NOT post a comment unless the task has an
explicit undocumented remainder with zero prior comment covering it."*

But the task's fix spans **two repos** (a client-platform theme + seo-god plugin, a companion
PR pair — the same shape covered by
[[review-companion-pr-cross-repo-plus-live-js-nodejs-verify-869efqnac]] and
[[cross-repo-companion-pr-verify-via-version-endpoint-deploy-lag-869ejuycr]]), and the
implementer's own last comment said so explicitly: *"Ships as a safe no-op until seo-god#868
is merged+deployed ... Moving to testing for human verification (and to track the seo-god#868
dependency for full effect)."* That companion PR (`owner/seo-god#868`) was still
**OPEN, non-draft, mergeable, fully tested, and never reviewed by anyone** — real, actionable
work sitting untouched, not a settled decision to leave alone.

## Why the literal carve-out reading is wrong here

The "documented remainder ⇒ don't comment/act" rule exists to stop an agent from re-litigating
a call a prior session already made on purpose (e.g. a deliberate HUMAN-GATED-TAIL deferral,
or a scope decision already explained and accepted). It is **not** meant to cover "a second PR
this same fix structurally requires is sitting open and nobody has looked at it yet" — that is
not a settled decision, it's an unfinished review. Reading the carve-out literally here would
have left the task sitting in `testing` while the actual og:tag deduplication never took
effect in the deployed plugin code at all (the theme's filter hooks are no-ops until the
plugin exposes the filters) — i.e., a task marked `testing` for a fix that, as merged, does
nothing yet. That is exactly the false-completion outcome the whole review protocol exists to
prevent.

## What was done instead

1. Confirmed `a client-platform#1342` (linked PR) was genuinely merged — terminal, no action on
   that side.
2. Found the companion `seo-god#868` was still open via the prior comment's own explicit
   dependency note (no extra search needed — it was named).
3. Reviewed it properly: read the diff (2 small `apply_filters()` wraps, additive-only,
   default-unchanged-when-unregistered), cross-checked the filter names
   (`seo_god_opengraph_data`/`seo_god_twitter_card_data`) and dropped keys against the
   *already-merged* theme PR's actual hook code (`bi_page_has_theme_social_tags()`,
   `add_filter('seo_god_opengraph_data', ...)`) to confirm the two repos' contracts actually
   match — they did, exactly.
4. Independently ran `php -l` plus the new test file and 6 pre-existing regression suites
   (test-727, 957, 1092, 1328, technical-audit-fixes, 1121) in the repo's own existing worktree
   for that branch (`C:/projects/seo-god-3007`), all green — did not just trust the PR body's
   claimed pass count.
5. Checked `ahead_by`/`behind_by` (2/0, clean — no scope creep) and confirmed no PR was stacked
   on this branch before merging.
6. Merged `seo-god#868` (squash, delete-branch), then posted one comment on the ClickUp task
   documenting that the dependency is now resolved and both halves are live on `develop`.
   Task stayed at `testing` (already correct, now actually true).

## Generalized rule

When the terminal-status-misfire branch fires (live status past `review`, the *named* PR is
merged) on a task whose own comment thread discloses a **cross-repo companion PR**, treat
"documented" as meaning *the gap is named*, not *the gap is resolved*. Before exiting silently:
check the companion PR's own state. If it is still open, non-draft, and mergeable, this is
real unreviewed work — review and merge it through the normal Step 2–4 flow (it's a small,
self-contained PR in its own right), rather than treating the terminal-status guard as
covering it. Only silent-exit when the companion PR is *also* already merged (both halves
verified live), or when the remainder is a genuine irreversible human-only action (matches
HUMAN-GATED-TAIL instead).

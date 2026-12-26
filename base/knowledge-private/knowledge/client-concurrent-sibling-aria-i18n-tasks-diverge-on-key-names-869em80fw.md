---
title: Two Concurrent a client-Insights i18n Tasks Independently Fixed the Same Aria-Labels With Different Keys and Colliding Seed-Version Bumps
source: task 869em80fw (PR #1150) vs sibling task 869em7r8w (PR #1151), a client-platform, 2026-08-20
type: pattern
date_integrated: 2026-08-20
tags: [concurrent-sessions, i18n, merge-conflict, wordpress, a client-platform, seed-version-guard, aria-label]
relevance_to_jengo: any two ClickUp tasks on the same board/repo that name overlapping symptoms under different titles can be dispatched to different sessions at the same time; this is the concrete failure shape when both touch shared, versioned seed files
---

# Two Concurrent a client-Insights i18n Tasks Independently Fixed the Same Aria-Labels With Different Keys and Colliding Seed-Version Bumps

## Core Claims

1. Task 869em80fw ("Screen-reader labels never translate ... sitewide") and task 869em7r8w
   ("Fix untranslated Type-page breadcrumb and shared sitewide chrome ... ARIA labels ...")
   were two *differently-titled, differently-ID'd* ClickUp tickets whose Done-when lists
   overlapped on real call sites: `footer.php`'s reg-bar and stats-band aria-labels,
   `taxonomy-bcc_category.php`'s Category-header aria-label, and `single-bcc_type.php`'s
   Type-header aria-label. Neither task's title mentions the other's distinctive nouns
   ("screen-reader" vs "breadcrumb"/"chrome"), so neither session's own topic-keyword PR
   search (the TODO-flow's own step 0/(b) protocol) would realistically have surfaced the
   other — both genuinely passed their own duplicate-check before implementing.
2. Both sessions independently reached PR-open/`review` status on the same day, each having
   done real, correct, verified work — but chose **different key names for the same landmark**:
   PR #1150 reused the already-React-seeded `rf.category_page.header_aria`/
   `rf.type.hero.aria_label` (the same keys `CategoryPage.tsx`/`TypePage.tsx` already call);
   PR #1151 introduced brand-new `category.header_aria`/`type.header_aria` keys instead. One
   call site (`taxonomy-bcc_category.php`'s "Types" region aria-label →
   `common.stat_types`) converged on the *identical* choice independently — confirming that
   choice was the objectively correct one, not just a coin flip.
3. Both sessions also independently bumped the exact same shared version-guard constants —
   `bi-chrome-i18n.php`'s `$seed_version` from `'chrome-v3'` to `'chrome-v4'`, and
   `bi-home-category-type-i18n.php`'s from `'home-category-type-v1'` to `'-v2'` — with
   *different* new key blocks inserted under each bump. This is the dangerous part: these
   version strings gate a whole function, not a single key (see
   [[a client-react-i18n-nlde-only-seed-ar-zh-gap-869em82u0]] for the general shape of this
   seed-versioning convention). Whichever PR merges second will hit a real textual conflict
   on that one line; a careless "keep theirs" resolution silently drops the other PR's new
   keys from ever seeding (the version guard already matches post-merge, so the check-then-
   insert loop is never re-entered for those rows) with zero error anywhere — the landmark
   just quietly stays English in production despite both PRs individually claiming to fix it.
4. Neither collision is visible from either PR's diff in isolation, nor from either PR's own
   `php -l`/harness pass (both were genuinely clean independently) — it only surfaces by
   diffing the two PRs' file lists against each other, which nothing in the standard TODO/
   review flow does automatically once each task's own duplicate-check has already passed.

## Why this differs from the simple-translation-manager precedent

[[stm-concurrent-sibling-fix-of-same-coverage-gap-collides-post-merge]] documents the same
general shape (two sibling PRs independently closing the identical gap) in a different repo,
with a different concrete mechanism: there, the collision was a PHPUnit fatal (duplicate class
declaration, stale function-name stub) that a full test run surfaces loudly after merge. Here,
the mechanism is a **silent** one: a version-string guard that, once satisfied, never re-runs —
so a naively-resolved merge conflict doesn't error, it just under-delivers, and only a targeted
"did every key I added actually get its seed rows in production" check would catch it. Loud
failures get fixed reflexively; silent ones need someone to think to look.

## Implications for Jengo

- **A same-repo topic-keyword PR search keyed to one task's own vocabulary is not enough to
  rule out a concurrently-dispatched sibling with different vocabulary for an overlapping
  symptom.** Both tasks here described "aria-labels don't translate" using non-overlapping
  words (screen-reader/region-labels vs breadcrumb/chrome/title-tag). When a task's scope is
  "sitewide" or "shared chrome," treat a same-day sibling task on the same repo/board as a
  standing risk even when a keyword search comes back clean — the risk is proportional to how
  broad/systemic the symptom is, not how specific the search term was.
- **Before finalizing a PR that bumps a shared, versioned seed-guard constant
  (`$seed_version`/`bi_stm_*_seed_version`/`bi_react_i18n_seed_version` in this repo), diff
  your own PR's file list against every other currently-OPEN PR touching the same file** —
  `gh pr list --repo <owner/repo> --state open --json number,files` and grep for the exact
  filename, not just a topic/ID search. A shared version constant is the single highest-risk
  line in any of these seed files precisely because a conflict there is silent, not loud.
- **When a genuine collision is found post-implementation, the right response is disclosure,
  not unilateral resolution.** Neither PR's author has standing to declare the other's key
  name wrong and rewrite it — that is a review-time call, potentially informed by which key
  is more architecturally consistent (here: reusing an already-React-seeded key beats
  minting a duplicate, un-synced one — see the `rf.category_page.header_aria` vs
  `category.header_aria` comparison above), but still a call for whoever reviews either PR to
  make deliberately, not something to silently fix in-flight. Post a clear side-by-side
  comparison as a PR comment on *both* PRs and a ClickUp comment on the task actually being
  worked, then leave both PRs' code as-is.

## Connections to Existing Knowledge

- [[stm-concurrent-sibling-fix-of-same-coverage-gap-collides-post-merge]] — same general
  pattern (two independent, individually-correct PRs collide only when combined), different
  concrete failure mode (loud PHPUnit fatal vs silent seed-guard under-delivery).
- [[a client-react-i18n-nlde-only-seed-ar-zh-gap-869em82u0]] — explains the seed-versioning
  convention (`$seed_version`/`get_option()`/`update_option()` check-then-insert-once guard)
  that makes the collision in this doc dangerous specifically because it's silent.
- [[a client-aria-label-i18n-scoped-out-deliberately-869em80fw]] — the refinement-session
  diagnosis that scoped task 869em80fw; didn't know about 869em7r8w at refinement time either,
  since that ticket didn't exist yet.

## Actionable Takeaways

- On any "sitewide"/"shared chrome"/broadly-scoped i18n or chrome-refactor ClickUp ticket in
  this repo, run `gh pr list --state open --json number,title,files` (unfiltered, no search
  term) once near the end of implementation and scan the `files` array for your own touched
  paths appearing in another open PR — cheaper and more reliable than guessing keywords.
- Treat a shared `$seed_version`-style constant bump as a signal to double-check for siblings
  specifically, even if every other duplicate-check passed clean.

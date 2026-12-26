---
title: Refinement-phase live verification of a locale-strip follow-up ticket found an undocumented 3rd cache site and a narrower-than-claimed prior fix
source: ClickUp task 869er3d9a refinement, a client-platform (a client Insights)
type: pattern
date_integrated: 2026-08-28
tags: [a client-insights, i18n, wordpress, refinement, verification, wp-transient, locale-routing]
relevance_to_jengo: a ticket's own Technical notes can be highly accurate on the parts it names and still be incomplete on scope — verifying the codebase during refinement (not just implementation) caught both a drift and a real gap the ticket's author didn't know about
---

# Refinement-phase code verification found scope the ticket author missed, even though every line number the ticket cited was accurate

## Core Claims

1. Task 869er3d9a asked to apply the `$bi_strip_locale_prefix` write-time cache fix (established by PR #1164, task 869en16fq — see [[a client-post-type-link-filter-order-defeats-clean-urls-locale-strip-869en16fq]]) to three files: `front-page.php`, `single-bcc_type.php`, `page-collection.php`. The ticket's own line numbers for all three files were verified essentially exact against `develop` (`single-bcc_type.php` and `page-collection.php`: zero drift on every number; `front-page.php`: exact on both link-building lines, `set_transient()` line numbers simply weren't given in the original ticket).
2. Despite that accuracy, a codebase-verification pass (dispatched as an Explore sub-agent during refinement, not left to the implementer) found **a third, undocumented cache site in `front-page.php`** at line 689 — a "last shown" anti-repeat tracker (`set_transient( $_last_key, $_feature['url'], DAY_IN_SECONDS )`) that caches a URL pulled from the same unstripped hero-feature pool as the ticket's named "hero feature pool" block, 30 lines below it. Same root cause, same file, same bug class — but the original ticket's Done-when only named two of the three sites in that file.
3. Separately, the *already-shipped* reference fix the ticket cited as precedent (`archive-bcc_type.php`, PR #1164) turned out to be narrower than the ticket's own prose implied: the ticket said the closure "strips a link (get_permalink()/get_term_link())" but the actual merged code only ever wraps `get_permalink()`. Two `get_term_link()` calls in the *same function*, feeding the *same cached transient* (`family_meta` → `bi_types_archive_v6_families`), are still raw/unstripped — the identical bug class, still latent, in the file everyone assumed was already fully fixed.
4. The closure's own span was off by a trivial amount (task said ~L104-121, actual is L104-124 — a 3-line undercount, almost certainly from counting only the `return $url;` line and missing the closing `};`). Trivial in isolation, but it's evidence that even a well-sourced technical note benefits from a live re-read rather than being copied forward as fact.

## Key Concepts

- **A ticket's own precedent citation is not automatically an accurate scope statement for that precedent.** The Technical notes here correctly named the file, PR number, and task ID for the reference fix — but generalized its behavior ("strips a link (get_permalink()/get_term_link())") beyond what the merged code actually does. A precedent citation should be re-read from the actual merged diff, not trusted as a complete behavioral description, when it's about to be reused as the pattern for new work.
- **"Same file, same bug class, but not named in the ticket" is a legitimate refinement-phase find, not scope creep to silently absorb.** The right move was: fold the undocumented same-file site (front-page.php's 3rd transient, same root cause, adjacent code) directly into the existing Done-when list — it's the same task's own natural scope, just under-described by the reporter. But the different-file gap (archive-bcc_type.php's own `get_term_link()` sites) went to a **separate follow-up ticket** (869er4ge4) instead of being bolted onto this one — different file, different acceptance criteria, would have silently expanded a "fix these 3 files" ticket into "fix these 3 files plus audit a 4th file everyone thought was done."
- **Dispatching a dedicated Explore sub-agent during refinement (not deferring verification to the implementer) is worth the cost when a ticket's Technical notes claim specific line numbers and cite a specific merged PR as precedent.** All three cost categories here were cheap relative to the value: confirming exact line numbers prevents an implementer from re-deriving them from scratch or trusting stale numbers; confirming the precedent PR's actual merged behavior (not just its commit message) caught a real latent bug; and the third-cache-site find would very likely have been missed by an implementer scanning only the two named blocks (they're not adjacent to the same variable — Block 2 builds `$bi_hero_feature_pools`, Block 3 reads it back 30+ lines later inside a different code path).

## Architecture / Mechanism

```
Refinement-phase verification pattern used here:
1. Read the ticket's own Technical notes / Done-when for every claimed file+line citation.
2. Dispatch one Explore sub-agent (not manual grep) with an explicit checklist:
   a. Confirm each named file exists at the stated path.
   b. Re-read the cited "reference fix" (the closure/pattern being reused) verbatim —
      note its actual span, not the ticket's estimate.
   c. For each target file, find EVERY set_transient() call, not just the ones the
      ticket named — check each one for the same "cached get_permalink()/get_term_link()
      without a strip" bug shape, independent of whether the ticket mentioned it.
   d. Check whether a shared/reusable version of the reference fix already exists
      (functions.php, a plugin class) before recommending the ticket promote one.
   e. Confirm the reference fix is actually merged into the default branch (git log,
      not just trusting the ticket's PR-number citation).
3. Fold same-file/same-root-cause finds into the SAME ticket's Done-when.
4. File different-file finds as a SEPARATE follow-up ticket, cross-linked both ways.
```

## Implications for Jengo

- When a refinement ticket names a specific "already fixed elsewhere, reuse that pattern" precedent, always re-verify the precedent's actual merged scope before writing Done-when items that assume it's fully general — a commit message or an earlier session's summary can describe a fix in broader terms than what actually shipped.
- When verifying target files for a "same bug in N files" ticket, grep for ALL instances of the underlying primitive (here: every `set_transient()` call) in each target file, not just the ones at the line numbers the ticket already names — a reporter who found 2 of 3 instances by manual inspection is a common, not rare, occurrence.
- The corollary to [[wordpress-locale-url-cached-transient-choke-point-normalization]]'s "Confirmed Occurrences" list: that list already flagged `archive-bcc_type.php` as "choke point present and correct" after PR #1164 — this session's verification shows "the fix that shipped there is narrower than its own docs describe" is a DIFFERENT and equally real risk from "the fix wasn't applied at all," and needs its own occurrence-tracking, not just a binary fixed/not-fixed per file.

## Connections to Existing Knowledge

- [[a client-post-type-link-filter-order-defeats-clean-urls-locale-strip-869en16fq]] — the PR #1164 fix this ticket reused as precedent; this doc's finding (get_term_link() sites unstripped) is a direct follow-up gap in that same file, filed as ClickUp task 869er4ge4.
- [[wordpress-locale-url-cached-transient-choke-point-normalization]] — the general "normalize at read time" pattern; this session's find is really about the newer write-time companion fix (introduced by PR #1164, occurrence 5 in that doc), not the original read-time choke point.

## Update — implementation (PR #1226, same day)

Even this refinement's dedicated Explore audit didn't fully close the gap: implementation found the cited "hero feature pool" `set_transient()` call actually persists THREE independent `url`-bearing fields (only one was named), the type/era cache had an unticketed `categoryUrl` alongside its cited `url`, and a genuinely new taint shape surfaced — an already-`bi_locale_url()`-processed value leaking into the cache via a fallback/reuse branch, not a raw unwrapped WP call. See occurrence 6 in [[wordpress-locale-url-cached-transient-choke-point-normalization]] for the full writeup; the takeaway for future refinement passes is to audit at "every `url`-shaped field per cached array," not "every `set_transient()` call."

## Actionable Takeaways

- During refinement of any "apply an already-proven fix to N more files" ticket, dispatch one Explore verification pass covering: exact line numbers, the ACTUAL merged scope of the cited precedent (not its commit-message description), every instance of the underlying bug primitive in each target file (not just the ticket-named ones), and whether a shared helper already exists for the pattern being duplicated.
- Same-file/same-root-cause finds belong in the same ticket's Done-when. Different-file finds belong in a new, cross-linked follow-up ticket — don't silently absorb scope, and don't silently drop the finding either.

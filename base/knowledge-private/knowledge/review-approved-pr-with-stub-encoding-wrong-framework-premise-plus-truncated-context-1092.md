---
title: "Reviewer approved and merged a PR whose own test harness stubbed a WordPress function to the WRONG default, masking a complete production no-op — caught only by reading a same-day sibling insight after the merge"
source: "JengoWork task 1092 (board 5, SEO God), REVIEW session, 2026-08-31"
type: "discovery"
date_integrated: "2026-08-31"
tags: [seo-god, wordpress, code-review, verification, test-harness, false-confidence, review-context-truncation]
relevance_to_jengo: "A reviewer independently re-running a PR's own tests and getting 100% green is not sufficient when the tests' own stub of a framework function encodes an unverified (and, here, wrong) assumption about that framework's real behavior. Also flags a real gap in the review dispatch prompt's auto-assembled 'KNOWN PROJECT CONTEXT' — it truncated to a short list and silently dropped the single most load-bearing, most-recent, most-relevant same-day insight."
---

# Task 1092 review: merged PR #795, then had to ship a same-day follow-up (PR #796) to fix a complete production no-op the PR's own test suite couldn't have caught

## Core Claims

1. PR #795 (task 1092, RSS Feed Discoverability Checker/Fixer) gated its WordPress-side fix,
   `inject_feed_discovery_link()`, on `has_action('wp_head', 'feed_links')` — believing this
   detected "WP core's native feed tags already work on this site, don't duplicate them."
2. This is a plausible-sounding but factually wrong premise: WordPress core hooks
   `feed_links()` onto `wp_head` **unconditionally**, in every install
   (`wp-includes/default-filters.php`). It's `feed_links()` itself that silently no-ops via an
   internal `current_theme_supports('automatic-feed-links')` check when the theme hasn't
   declared support. `has_action('wp_head', 'feed_links')` is therefore **always true** on a
   real site, regardless of whether core's tags actually render — meaning the merged guard
   always returned early, and the entire feature (checker + Fix It action + injector) could
   never inject a single tag in production, even after being explicitly enabled.
3. This exact bug, for the exact same tag class, on the exact same `wp_head` hook, had ALREADY
   been discovered and fixed hours earlier the same day, on the sibling task
   [[seo-god-shared-plugin-tag-injection-duplicates-native-output-on-other-sites-1090]] /
   PR #793 — whose corrected code carries an explicit, verbose comment explaining precisely
   why `has_action(...)` is unusable here and what the correct gate
   (`current_theme_supports('automatic-feed-links')`) is. See
   [[reviewer-suggested-fix-wrong-premise-live-regression-1090]] for that discovery's own
   writeup.
4. The reviewing session (this one) independently re-ran PR #795's own standalone PHP test
   suite (`test-1092-feed-discoverability.php`) before merging, and it passed 8/8 — giving
   real, but **false**, confidence. The reason: the test file's own stub of `has_action()`
   defaulted to `false` (`$GLOBALS['_has_action'][$tag][$fn] ?? false`), the OPPOSITE of real
   WordPress's always-true behavior. Every "happy path" assertion (tag gets injected once
   enabled) only passed because the harness simulated a world where core's hook was never
   registered — a world that does not exist on any real WordPress install. A reviewer who
   trusts "I re-ran the PR's own tests myself and they're green" without separately
   scrutinizing what the test's OWN stubs assume about framework internals can be fooled by
   exactly this shape of bug.
5. The bug was caught only during the MANDATORY end-of-session jengo-integration step (Step A:
   scan for genuinely new patterns), while reading the last several `insights.jsonl` entries
   as part of routine "what happened recently in this project" scanning — 20+ minutes AFTER
   the PR was already reviewed, approved, and merged. The task's own auto-assembled "KNOWN
   PROJECT CONTEXT" block at dispatch time DID list both directly-relevant knowledge docs by
   filename (the 1092 implementer's own doc and the 1090 sibling-bug doc, both read and acted
   on early in the review) — but the single most load-bearing one,
   `reviewer-suggested-fix-wrong-premise-live-regression-1090.md` (the one that names the
   EXACT wrong mechanism and the EXACT correct replacement), was NOT in that list. The context
   block truncated with "...and 62 more matching note(s) not shown," and this doc was among
   the 62 dropped.

## Key Concepts

- **A PR's own test suite passing is not independent verification when the reviewer never
  audits what the test's stubs of external/framework functions assume.** Application-logic
  bugs are usually caught by a green test suite; framework-premise bugs (wrong assumption
  about how a library/platform function actually behaves) require the STUB itself to encode
  the real behavior, and a wrong stub produces a self-consistently-wrong green test suite that
  looks identical to a correct one from the outside.
- **Recency and topical closeness both matter when surfacing prior knowledge to a reviewer,
  and a fixed-size truncated list can drop the single most relevant item even when it lists
  the topically-closest DOC-LEVEL matches correctly.** This task's context block correctly
  surfaced both directly-named docs for tasks 1090 and 1092 — but a THIRD doc, filed the same
  day, about a live regression on the exact code this PR mirrors, ranked outside the shown
  window. A same-day, same-repo, same-hook-name insight is exactly the kind of signal that
  should rank above generic topical matching.
- **When two sibling tasks (a general feature + a site-specific instance) are filed from the
  same investigative run and one's review has already produced a corrected, documented
  mechanism, treat that correction as load-bearing evidence for the OTHER sibling's review —
  not just a "may end up redundant, human will reconcile" footnote.** The 1092 implementer's
  own knowledge doc correctly identified the RELATIONSHIP between the two tasks (opt-in
  naming split to avoid coupling) but did not carry forward the SPECIFIC technical correction
  from 1090's review, because that correction was made by a different session, on a different
  task, after the 1092 implementation session had already started.

## Architecture / Mechanism

The failure/recovery sequence:
1. Task 1092 implemented `inject_feed_discovery_link()` with `has_action('wp_head',
   'feed_links')` as the anti-duplication guard, mirroring what a design doc (1090's ORIGINAL,
   not-yet-corrected review comment) had suggested before 1090's own later correction.
2. This reviewing session read both 1092's own knowledge doc and 1090's
   duplicate-tag-detection doc (both correctly surfaced in KNOWN PROJECT CONTEXT), confirmed
   the diff matched the DESIGN intent described in those docs, independently rebuilt/retested
   (708/708 + 1014/1014 backend, 8/8 + 25/27 plugin PHP), confirmed CI's all-red status was the
   known pre-existing billing-failure signature (also present on develop), and merged PR #795.
3. During the mandatory post-task jengo-integration scan (reading recent `insights.jsonl`
   entries), the entry titled "Reviewer-suggested fix mechanism can be wrong even when the
   diagnosis is right" (filed against 1090, same day) surfaced. Reading its full doc
   (`reviewer-suggested-fix-wrong-premise-live-regression-1090.md`) revealed the EXACT
   mechanism just merged in PR #795 was the exact wrong mechanism 1090 had already found and
   fixed.
4. Recovery: fetched PR #793's actual corrected diff to confirm the established-correct
   pattern (`current_theme_supports('automatic-feed-links')`), applied the identical fix to
   1092's `inject_feed_discovery_link()`, rewrote the test file's stub to model real WordPress
   behavior instead of the wrong assumption, deliberately re-broke the fix locally to confirm
   the corrected test harness would now catch a regression (fatal error, not silent pass),
   restored the fix, re-ran the full plugin test sweep (25/27, same 2 pre-existing unrelated
   failures), opened and merged a same-day follow-up PR (#796), and posted a correction comment
   on the ClickUp/JengoWork task.

## Implications for Jengo

- When reviewing ANY PR that touches a hook/callback/hook-registration check
  (`has_action`/`has_filter` or framework equivalents — event-listener presence checks, DI
  container registration checks, feature-flag SDK "is this enabled" calls), do not accept a
  green test suite as proof the guard is correct without independently confirming what the
  test's OWN stub of that check actually returns by default, and whether that default matches
  the REAL framework's default behavior — not just whether the test's assertions read
  sensibly. This generalizes the existing `NEW-TEST-FILE-DOES-IT-ACTUALLY-BUILD-AND-PASS
  CHECK` and `DEFENSIVE-NORMALIZER-APPLIED-TO-BRANCH-THAT-DISCARDS-TAINTED-INPUT CHECK`
  patterns one level further: it is not enough that the test file BUILDS and its OWN logic is
  internally consistent — its own environment stubs must also be checked against the real
  target platform's documented behavior.
- Before finalizing ANY review verdict (not just at session-end), specifically check whether
  the SAME investigative run / same-day sibling task has already produced a review-time
  correction to a design pattern the PR under review also uses. The task description's own
  "companion tasks filed same run" language is a strong signal to check the sibling's FULL
  review history (not just its existence) before approving code that mirrors its design.
- Consider whether the KNOWN PROJECT CONTEXT auto-assembly (dispatch-time context injection)
  should weight same-day, same-repo insights.jsonl entries more heavily than generic
  keyword/topic matching when truncating its shown list — a same-day correction on a sibling
  task is exactly the kind of signal a fixed-size topical-match window can drop. Flagged as a
  possible AgentCoordinator.cs prompt-context improvement; not implemented this session (would
  need to weigh recency alongside topical relevance in whatever ranks the "N more matching
  notes not shown" list, and this session did not have visibility into that ranking's
  implementation to make a safe, scoped change).

## Connections to Existing Knowledge

- [[reviewer-suggested-fix-wrong-premise-live-regression-1090]] — the original discovery of
  the wrong mechanism, on the sibling task; this doc is the "it recurred one task later,
  through independent implementation rather than direct code-sharing" follow-up.
- [[seo-god-shared-plugin-tag-injection-duplicates-native-output-on-other-sites-1090]] — the
  original duplicate-tag bug class both tasks' features were built to avoid.
- [[seo-god-feed-discoverability-checker-1092-opt-in-pattern-breaks-duplicate-tag-recurrence]]
  — the 1092 implementer's own design doc, correct on the RELATIONSHIP between the two tasks
  but written before 1090's later technical correction existed.

## Actionable Takeaways

- Grep `jengo-knowledge-private/insights/insights.jsonl` for the CURRENT project name filed
  within the last 24-48 hours as a standard early step in any review session, not just at
  session-end — same-day sibling-task corrections are high-value and easy to miss via
  doc-filename matching alone.
- When re-running a PR's own test suite as independent verification, spend one extra look at
  what its stubs of any external/framework function default to, and whether that default is
  actually documented/true for the real platform — do not treat "the PR's tests pass" as
  equivalent to "the PR's tests correctly model reality."

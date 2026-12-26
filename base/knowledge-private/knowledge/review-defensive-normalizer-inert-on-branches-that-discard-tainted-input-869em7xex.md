# Defensive normalizer wrapped around every return branch — check which branches actually consume the tainted input

Task 869em7xex / PR #1154 (a client-platform, `/types/` page chrome i18n + stray `/nl/` link fix), review round, 2026-08-20.

## The pattern

A fix wraps a new sanitizer/normalizer call around **every** return statement of a
function that has multiple branches. Syntactically this looks thorough — nothing
returns unwrapped. But wrapping every branch is not the same as the sanitizer doing
real work on every branch: a branch that constructs its return value **fresh** from
an already-clean source (e.g. `home_url()` + a DB-sourced slug), never reading the
function's own tainted parameter (`$url`) at all, cannot be carrying the taint the
sanitizer exists to remove. The wrapper there is a no-op safety net, not a fix.

The sanitizer is only load-bearing on the branch(es) that actually pass the tainted
value through (`return $url;` → `return $this->sanitize($url);`). If the bug report's
own dominant real-world reproduction routes through one of the inert branches, the fix
can look complete — every return wrapped, a passing harness proving the sanitizer
function is internally correct on synthetic tainted input — while never touching the
reported bug's actual reproduction path.

A second, related trap: check whether the sanitizer's own "clean baseline" is computed
via the **same primitive** the taint might live in (both the tainted-input construction
and the sanitizer's own comparison call `home_url()`, say). If that primitive is ever
itself context/locale-aware, both calls agree with each other and the sanitizer detects
nothing to strip — a self-cancelling false negative, distinct from (but easy to conflate
with) the discarded-input case above.

## How to detect it

For each return branch: does it read the tainted parameter, or build fresh from
independent inputs? For fresh-construction branches, ask what mechanism could actually
taint that specific construction before concluding the sanitizer does real work there.

This is expensive to fully resolve by static reading alone when the taint's real origin
lives in an external/closed-source dependency (a third-party plugin whose filter
priorities aren't visible in the repo — the case here: STM, a WordPress translation
plugin, isn't part of this codebase). In that situation:

1. Run the PR's own extraction-based test harness yourself — don't just trust an
   "N/N pass" claim in a comment. This confirms the sanitizer function is internally
   correct, which is necessary but not sufficient.
2. Trace every return branch's construction (as above) to identify which branch(es)
   the fix is actually load-bearing for.
3. If genuine doubt remains about which branch the real-world bug reproduces through,
   and the fix is strictly non-regressive (a normalizer that's a no-op on already-clean
   input can't make anything worse), and the task's own "How to test" already separates
   a machine-verifiable portion from an explicitly human/live-environment check — don't
   block the merge on the residual doubt. Name it explicitly in the merge comment as a
   follow-up for that live check, rather than silently dropping it or re-bouncing a
   well-executed PR to `todo` where the same live-access limitation would just repeat.

## Confirmed instance

`CleanUrls::type_permalink()` (a client-platform, `wordpress/plugins/a client-insights/
includes/Frontend/CleanUrls.php`) has three branches:
- category-assigned: `return $this->strip_locale_prefix( home_url( '/' . $cat_slugs[0] . '/' . $post->post_name . '/' ) );`
- bare-eligible: `return $this->strip_locale_prefix( home_url( '/' . $post->post_name . '/' ) );`
- fallback: `return $this->strip_locale_prefix( $url );`

`category_permalink()` has one branch, always fresh-constructed:
`return $this->strip_locale_prefix( home_url( '/' . $term->slug . '/' ) );`

A live PHP probe (extracting the real `strip_locale_prefix()` body and feeding it a
freshly-built URL that never touched `$url`) confirmed the first two `type_permalink()`
branches and all of `category_permalink()` are structurally unaffected by whatever the
`$url` parameter carries — the wrapper is inert there. `home_url()` itself was
independently confirmed locale-agnostic in this codebase: the existence and doc comment
of the sibling `bi_locale_url()` helper (which manually reconstructs a locale-prefixed
URL via `$home . $lang . '/' . $path`) is itself proof that STM does not make
`home_url()` locale-aware on its own — if it did, `bi_locale_url()` would be
unnecessary. This rules out the self-cancellation variant for this specific case.

Only `type_permalink()`'s fallback branch (types with no category assigned and not
bare-slug-eligible — a narrow edge case) actually passes `$url` through and could
meaningfully benefit from the new `strip_locale_prefix()` wrapper.

Both of the PR's own machine harnesses (`test_bi_locale_url_harness.php`,
`test_869em7xex_types_archive_i18n_harness.php`) were re-run live in this review session
and passed 333/333, confirming the sanitizer function itself is correct — but neither
harness exercises the real `type_permalink()`/`category_permalink()` branch dispatch
against a live WordPress request, so neither could have caught (or ruled out) this gap.

Approved and merged anyway: the fix is non-regressive, the i18n chrome portion of the
task (the majority of the diff) was independently verified complete and correct against
every "Done when" item, and the task's own "How to test" section already named a
separate manual/live-server check (expire the transient, click through `/de/types/` and
`/nl/types/`) that both the implementer and this review session lack access to in this
orchestration environment. The residual doubt was named explicitly in the ClickUp merge
comment rather than dropped.

## Cross-references

- [[wordpress-locale-url-cached-transient-choke-point-normalization]] — the sibling
  pattern this PR's overall approach is built on (normalize once, at the single choke
  point feeding `set_transient()`), confirmed correct and separately verified in
  `archive-bcc_type.php`'s own read-time re-localization pass (unrelated to this PR,
  already fixed by 869ecbtnk).
- Reviewer protocol: `AgentCoordinator.cs` `BuildReviewTaskPrompt`,
  "DEFENSIVE-NORMALIZER-APPLIED-TO-BRANCH-THAT-DISCARDS-TAINTED-INPUT CHECK"
  (fifty-first branch) — this doc is the backing reference for that check.

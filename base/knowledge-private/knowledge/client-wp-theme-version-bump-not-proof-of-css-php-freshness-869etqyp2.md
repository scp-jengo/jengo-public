---
title: WordPress theme BI_THEME_VERSION match + green build-status.json is not proof the live CSS/PHP output is current — and a higher-specificity modifier rule can silently keep overriding a token fix
source: task 869etqyp2 + 869etqypa (a client Insights, outline-button restyle + letterspacing token)
type: pattern
date_integrated: 2026-09-01
tags: [deploy-drift, a client-platform, wordpress, css-specificity, cloudflare-cache, verification-gate, playwright]
relevance_to_jengo: "Two compounding traps that both produce the same symptom — 'I made the fix, the source is correct, but the live/computed result is still wrong' — on any CSS/design-token change. Neither is caught by reading the diff or by the previously-documented backend version-endpoint freshness check."
---

# WP theme version bump ≠ freshness; a duplicate/higher-specificity rule can silently undo a token fix

## Core Claims

1. **On this repo's WordPress theme, a matching `BI_THEME_VERSION` (or a green
   `wordpress: success` entry in `build-status.json`) is not proof the live site is
   serving current code** — unlike the backend API's SHA-embedded `/api/version`
   endpoint (see [[a client-live-remote-verification-and-deploy-freshness-before-blaming-code]]),
   the theme has no equivalent live-content fingerprint. Confirmed on 2026-09-01: PR
   #1256's merge commit was a provable ancestor of the tag the build agent reported
   deploying successfully that same day, yet `curl -sI` on the live `brand-home.css`
   showed `cf-cache-status: HIT` with `last-modified` from the *day before* that
   "successful" deploy — Cloudflare was serving a cached asset the deploy never
   actually invalidated. Worse: this wasn't only a CDN-cache problem. The theme also
   prints CSS custom properties from PHP on every request
   (`BrandStyle::print_css_vars()`, not a cacheable static asset) — and those were
   *also* stale (`--bi-ls-overline` resolved to the pre-PR#1256 `0.32em` instead of the
   already-shipped `1px`), meaning the deployed PHP source itself, not just the CDN
   cache, was behind `develop` HEAD.
2. **A CSS "fix" applied to the wrong specificity layer can be completely inert in
   production while looking correct in the diff.** `.bi-curated-closing__actions
   a.is-secondary` has one extra class over the shared base selector
   `.bi-curated-closing__actions a` — so its own `color: var(--gold)` always won the
   cascade regardless of which rule was declared later in the file. PR #1256 correctly
   fixed the base rule's text color but never touched `.is-secondary`'s own override,
   so "Ask the AI" kept rendering gold text through an entire merged-and-deployed PR
   that explicitly claimed to fix exactly this.
3. **A narrow "find hardcoded values matching the old default" sweep can miss a
   second, later definition of the exact same class that reintroduces the old value.**
   While converting ~28 hardcoded `.24em`–`.32em` letter-spacing declarations to
   `var(--bi-ls-*, 1px)` (task 869etqypa), 3 of the ~30 classes touched had a *second*
   rule elsewhere in the same file for the identical selector — one inside a mobile
   `@media` breakpoint override, one a plain duplicate definition later in the file
   (same specificity, later wins), one a shared base utility class
   (`.ch-sec-eyebrow`) that only had a *more specific compound-selector* override
   fixed, leaving the base class itself (used everywhere else) still on the old value.
   None of these would show up from re-reading the lines you just edited — only from
   grepping the whole file for every other occurrence of the same class name and
   checking each one for its own `letter-spacing` (or whichever property) declaration.

## Key Concepts

- **Two independent staleness layers on this repo's WordPress deploy**: (a) Cloudflare
  edge cache for static theme assets (`*.css`, keyed by `?ver=X` query string but not
  actually invalidated by a version bump alone), and (b) the deployed PHP source files
  themselves lagging `develop` HEAD. A version-string match (`?ver=0.6.95` in the
  `<link>` tag matching `BI_THEME_VERSION` in the deployed `functions.php`) only proves
  the deploy *ran*, not that it *changed anything* — check actual byte content
  (`curl` the asset directly, or read a live-computed CSS custom property) before
  trusting a version number.
- **Specificity-layered token fix**: when a design-token migration (e.g. "gold text →
  white text on outline buttons") touches a *shared* base rule, always grep for every
  modifier/pseudo-class variant of that same selector (`.is-secondary`, `.is-active`,
  `:hover`, mobile `@media` overrides) and check whether each one *also* sets the
  property being migrated with its own hardcoded value — a modifier with equal-or-higher
  specificity than the base rule will silently win regardless of source order.
- **Duplicate-selector CSS sweep**: for every class edited during a token migration,
  regex-search the whole file for every other occurrence of that literal class name (not
  just the first hit) and inspect each matching rule block for the same property. A
  handful of confirmed duplicates in a 13,000-line stylesheet is enough to justify this
  as a standard step, not a one-off.

## Architecture / Mechanism

Live-DOM verification technique used to prove correctness *despite* the deploy being
stale (can't wait for a real deploy to confirm a fix works): log into `/wp-admin` with a
vault-stored admin credential (bypasses this repo's `UnderConstruction.php` guest gate,
`is_user_logged_in()` check), then use Playwright's `page.add_style_tag(content=<the
actual edited CSS file's content>)` against the *real* live page — this exercises the
real, already-resolved `--line`/`--fg`/`--gold` custom properties and the real DOM
structure, while the injected stylesheet supplies exactly what the deploy *would* ship.
For properties whose live custom-property value was itself confirmed stale
(`--bi-ls-overline`/`--bi-ls-button`), an additional `:root { --x: Y !important; }`
override simulated "once the separately-filed deploy issue is fixed" so the token-wiring
correctness of the CSS edit could be verified independently of the deploy bug.

```python
# proves the .is-secondary text-color fix resolves correctly against real live tokens,
# without needing a real deploy
page.add_style_tag(content="""
body.bi-brand-skin .bi-curated-closing__actions a.is-secondary {
  background: transparent; border-color: var(--line); color: var(--gold);
}
""")
# getComputedStyle afterward: borderColor rgb(77,71,46) [#4D472E], color rgb(232,200,104) [#E8C868]
```

Duplicate-selector sweep technique (Python regex over the raw CSS, not a real parser —
good enough to find every `{...}` block whose selector contains a given class and print
its `letter-spacing` if it has one):

```python
blocks = list(re.finditer(r'([^{}]+)\{([^{}]*)\}', text))
for m in blocks:
    sel, body = m.group(1), m.group(2)
    if re.search(re.escape(cls) + r'(?![\w-])', sel):
        ls = re.search(r'letter-spacing:\s*([^;]+);', body)
        if ls: print(sel, ls.group(1))
```

## Implications for Jengo

- On any CSS/design-token PR for this repo (or likely any WordPress theme with a
  similar CDN in front of it), do not trust a `BI_THEME_VERSION` bump or a green
  build-agent status as proof the fix is live — `curl -sI` the actual asset URL and
  check `last-modified`/`cf-cache-status`, and if the theme prints tokens via inline
  PHP `<style>`, read the live computed custom-property value directly
  (`getComputedStyle(document.documentElement).getPropertyValue('--x')`) rather than
  assuming it matches what `develop` HEAD would produce.
- When migrating a hardcoded value to a design token, always also grep the *entire*
  file for every other occurrence of the touched selector/class, not just fix the one
  instance you found via a value-pattern search — a value-pattern search
  (`.28em|.32em`) only catches instances that still use values close to the *old*
  default; it structurally cannot catch a differently-valued duplicate (`.25em`,
  `.34em`, `.2em`) for the same class sitting elsewhere in the file.
- A live-meeting spec correction mid-implementation (a human directly overriding part
  of the original ticket's stated Done-when criteria — here, "no outline button should
  ever show gold text" turned out to have a deliberate, narrower exception for paired
  secondary buttons) takes priority over the original ticket text. Don't finish
  implementing the original literal wording once a more specific, more recent human
  instruction supersedes it — re-verify against the new instruction before shipping.

## Connections to Existing Knowledge

- [[a client-live-remote-verification-and-deploy-freshness-before-blaming-code]] —
  established the backend API version-endpoint freshness check; this doc's finding is
  the WordPress-theme-side analog, where no such endpoint exists and the failure mode is
  subtler (a version *string* can match while content doesn't).
- [[a client-wordpress-deploy-hourly-cycle-plus-substring-grep-false-positive-869em6p64]]
  — same build-agent log, different specific gotcha (grep false positives vs. this
  doc's "green status without actual content refresh").
- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] — the
  `page.add_style_tag` live-DOM verification technique builds directly on the Playwright
  availability pattern documented there.

## Actionable Takeaways

1. For any a client Insights CSS/theme PR: `curl -sI` the actual changed asset on
   production and check `last-modified`/`cf-cache-status` before assuming a prior
   merged PR is actually live — don't infer freshness from a version-string match alone.
2. When a design-token migration touches a shared/base selector, explicitly search for
   every modifier class (`.is-*`, `:hover`, `:not(...)`) and every `@media` override of
   the same selector, and verify each one doesn't reintroduce the old value via higher
   or equal specificity.
3. When converting hardcoded values matching an old default to a token, follow up with
   a whole-file duplicate-selector sweep (regex over `{...}` blocks) rather than trusting
   that a value-pattern grep already found every instance.
4. Treat a live human correction mid-session as authoritative over the original ticket
   text, and re-verify (not just re-read) every already-implemented piece against it.

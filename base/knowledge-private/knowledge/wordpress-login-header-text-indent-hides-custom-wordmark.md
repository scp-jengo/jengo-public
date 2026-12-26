# WordPress login header text-indent hides a custom wordmark override

## The gotcha

WordPress core's default login page styling (`wp-login.php`) hides the header link's
text off-screen and shows a background-image logo instead:

```css
.login h1 a, .login h1 a:hover {
    background-image: url(...wordpress-logo.svg...);
    text-indent: -9999px;   /* shoves the actual link text off-screen */
    ...
}
```

A theme that wants to replace the WordPress logo with its own text-based wordmark
(via `login_enqueue_scripts`) typically writes an override like:

```css
#login h1 a {
    background-image: none !important;
    color: var(--fg) !important;
    font-family: var(--f-display);
    font-size: 1.75rem;
    ...
}
```

This looks complete — it kills the background image and sets a visible color/font — but
if it never explicitly resets `text-indent`, the WP core rule's `-9999px` value still
applies (CSS resolves per-property: two rules touching *different* properties on the same
element both apply, regardless of specificity). The result: the wordmark text (and any
`::after` pseudo-element content, since `text-indent` is inherited by generated content's
line box) renders completely invisible — not wrong color, not clipped, just gone, leaving
a blank gap where the logo used to be.

## Why this is easy to miss in review

- The DOM is completely correct: `curl`-ing the raw HTML shows `<h1><a>a client</a></h1>`
  exactly as intended.
- The custom `<style>` block, read in isolation, looks complete — every property a reviewer
  would think to check (background, color, font, size) is there.
- A PR can claim "Playwright render confirms it looks right" and be describing a render
  that didn't load WordPress's actual `login.min.css` (e.g. a static/isolated markup
  snapshot), so the missing-property bug never surfaces in that check.
- The bug is invisible specifically because nothing throws an error and no diff-based
  code review would flag "you forgot to override a property that isn't even mentioned in
  your diff."

## Confirmed instance

a client Insights, task 869ea1cdv / PR #697 (merged) added a `login_headertext` filter,
a tagline, and a background gradient — all three worked. The wordmark itself was invisible
the entire time, both before and after PR #697 (confirmed via `git show <merge-sha>^` — the
bug pre-dates that PR entirely; the PR only ever fixed the link's *text content*, never the
CSS that made the text visible in the first place). Testing-failed surfaced it; a live
headless-browser screenshot (not just a curl of raw HTML) is what actually caught it. Fixed
with one line: `text-indent: 0 !important;` on the override selector. Follow-up PR #757.

## How to apply

When reviewing or writing any theme override of a WordPress-core-hidden or
background-image-replaced element (the login `h1 a`, admin bar branding, etc.):
1. Check whether the core rule uses an off-screen technique (`text-indent`,
   `clip`/`clip-path`, `overflow:hidden` + zero dimensions) to hide default text, not just
   a background-image swap.
2. If so, the override must explicitly reset *that specific property* — killing the
   background image is necessary but not sufficient.
3. Verify with an actual rendered screenshot against the *real* page (the live site or a
   local WP install with core CSS loaded), not just a DOM/markup check or an isolated
   render that skips WordPress's own stylesheets. A "Playwright render of the markup"
   claim is only trustworthy if the render genuinely included the full page's CSS cascade.

## Connections

- [[a client-shipped-titles-need-live-verification]] (memory) — this is a concrete example
  of a merged PR's own verification claim being wrong despite citing a specific tool
  (Playwright) by name.

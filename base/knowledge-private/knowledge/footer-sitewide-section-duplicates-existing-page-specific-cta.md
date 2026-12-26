---
title: A "site-wide default" section added to a shared footer/header template duplicates on pages that already implement it themselves
source: task 869ejb40f (a client Insights), round 3, 2026-08-15
type: pattern
date_integrated: 2026-08-15
tags: [wordpress, php, footer.php, get_footer, duplicate-render, page-template, dual-render-family]
relevance_to_jengo: recurring a client-platform WordPress theme class of bug; the fix pattern (gate the shared insertion on the page types that already have their own copy) generalizes to any theme with a get_footer()/get_header() shared include plus several distinct Template Name: page templates
---

# Site-wide default section vs. existing page-specific implementation

## Core Claim
Adding a "site-wide fallback" UI section unconditionally into a shared template partial
(`footer.php`, rendered via `get_footer()` on every page) duplicates the same content on any
page that already renders an equivalent section itself via its own page template. The bug is
invisible in the diff — the new section is syntactically correct and renders fine in isolation
- it only shows up as a live visual defect on the specific pages that already had one.

## Concrete Instance
a client-platform / a client Insights WordPress theme, task 869ejb40f:
- Round 1 (#1064) added a "Continue exploring" CTA into the footer's existing stat band.
- Round 2 (#1065), per the owner's own correction, reverted that restyle and instead added a
  brand-new `<section class="bi-reg-bar">` directly into `footer.php`, unconditionally, "so
  pages without their own closing CTA get it too."
- The stated intent ("pages *without* their own closing CTA") was never actually implemented
  as a condition — the section was added with no guard at all.
- 4 page types already had their own, differently-classed version of the identical
  eyebrow+heading+buttons block: `front-page.php` (`bi-reg-bar`, pre-existing from an earlier
  task), `page-bcc.php` (`bi-bcc-cta`), `page-collection.php` (`bi-col-cta`), and
  `archive-bcc_type.php` (`bi-types-cta`). All 4 got the CTA rendered twice.
- A live QA pass (a team member) caught it on the homepage specifically ("CONTINUE EXPLORING... 1st...
  BCC band... CONTINUE EXPLORING... 2nd, identical").

## Fix Pattern
Gate the shared/footer insertion behind an explicit check for every page type that already
carries its own equivalent section, rather than trusting the commit message's stated intent
to be self-enforcing:
```php
$bi_footer_has_own_closing_cta = is_front_page()
    || is_page_template( 'page-bcc.php' )
    || is_page_template( 'page-collection.php' )
    || is_post_type_archive( 'bcc_type' );
if ( ! $bi_footer_has_own_closing_cta ) {
    // render the shared section
}
```
`is_page_template()` matches on the theme-root filename for pages using `Template Name:`
custom templates (WP admin's Page Attributes → Template dropdown); `is_post_type_archive()`
matches WP's own `archive-{post_type}.php` template-hierarchy file. Neither requires reading
the target page's slug or hardcoding a page ID.

## How To Find All The Duplicates
Don't rely on eyeballing the one page a bug report names. Grep the theme for the section's own
CSS class AND for the literal heading/eyebrow text separately — a page can reimplement the same
message under a completely different class name (`bi-bcc-cta` vs `bi-reg-bar`), so a
class-name-only grep misses it:
```bash
grep -rln "bi-reg-bar" wordpress/theme/*.php
grep -rln "Continue exploring\|Ready to explore" wordpress/theme/*.php
```
The second grep is the one that actually surfaces every affected page template.

## Connections to Existing Knowledge
Sibling of the dual-render pattern already documented for this repo
(`a client-react-frontend-navcss-dormant-namespace-collision.md` and the homepage
PHP-vs-React dual-render entries) — same root shape ("the same UI concept exists in two places
that don't know about each other"), but the axis here is PHP template vs. PHP template
(page-specific vs. shared footer), not PHP vs. React.

## Actionable Takeaway
When a task/reviewer says "make this appear on every page via the footer" for content that
sounds like it might already exist somewhere as a page-specific closing CTA, grep for the
heading text across `wordpress/theme/*.php` BEFORE writing the shared insertion, not after a
live QA round catches the duplicate.

---
title: WordPress wp_head fires before the_content — a shortcode "did it render" runtime flag never gets set in time
source: seo-god task 931 (Testimonial/Review Schema Generator), PR #753
type: pattern
date_integrated: 2026-08-29
tags: [wordpress, wp_head, shortcode, json-ld, schema.org, timing-bug]
relevance_to_jengo: recurring WordPress-plugin-development gotcha for any SEO God feature that emits page-scoped JSON-LD alongside a shortcode-rendered section
---

## The trap

A natural first design for "emit JSON-LD only on pages that actually show this shortcode's
section" is a runtime flag set inside the shortcode's render callback:

```php
private $rendered_this_request = false;

public function render_shortcode($atts) {
    $this->rendered_this_request = true;
    // ... build and return the HTML ...
}

public function output_schema() {
    if (!$this->rendered_this_request) return; // BUG: always false here
    // ... echo JSON-LD ...
}
```

This looks correct and will pass a naive manual test if the shortcode happens to be on the
homepage (where a separate `is_front_page()` branch masks the bug). It silently fails everywhere
else: `wp_head` fires while building `<head>`, which is *before* the theme calls `the_content()`
in the page body. The shortcode callback — and therefore the flag — never runs before
`output_schema()` reads it. The JSON-LD is dropped on every non-homepage page that has the
shortcode, with no error or warning.

## The fix

Don't infer "does this page have the shortcode" from a runtime side effect. Check the page's
*stored* content directly, before rendering, using WordPress's own `has_shortcode()`:

```php
private function current_page_has_shortcode() {
    if (!is_singular()) return false;
    $post_id = get_the_ID();
    if (!$post_id) return false;
    $content = get_post_field('post_content', $post_id);
    return is_string($content) && has_shortcode($content, 'my_shortcode');
}
```

Called from both `output_schema()` (gates JSON-LD) and `enqueue_styles()` (gates the CSS
enqueue) — both hooks that also run before `the_content`, so both have the identical bug
potential.

## Precedent in this codebase

`class-faq-display.php`'s `output_faq_schema()` avoids this class of bug entirely because it
doesn't need a "did the content render" signal — it reads a *persisted* per-post flag
(`FAQ_Meta_Helper::get_faq_enabled($post_id)`) that was set ahead of time by a sync/admin action,
not by another hook firing later in the same request. The general rule: any `wp_head`-hooked
JSON-LD emitter must derive its "should I emit" condition from something that already exists
before `wp_head` runs (post meta, a stored option, `has_shortcode()` against raw content) —
never from a flag another later-firing hook sets.

## Caught how

Caught during implementation, not during review or live testing — the WordPress hook ordering
(`wp_head` in `<head>` vs. `the_content` in the page body) was reasoned through explicitly while
writing `class-testimonial-display.php` for task 931, before the wrong version was ever
committed. Worth remembering as a design-time check for the *next* WP plugin feature that pairs
a shortcode with page-scoped `wp_head` schema, rather than something to catch via manual testing
after the fact.

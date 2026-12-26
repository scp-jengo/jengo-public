---
title: Markup-driven schema injection survives WordPress live/git deploy drift
source: task 858 (JengoWork board 1, a client project.com), 2026-08-28
type: technique
date_integrated: 2026-08-28
tags: [wordpress, structured-data, json-ld, deploy-drift, output-buffering, a client project, faqpage]
relevance_to_jengo: general-purpose fix pattern for "add structured data to a WordPress site whose live templates have drifted from git" — applies beyond this one project
---

# Markup-driven schema injection survives WordPress live/git deploy drift

## Core Claims
1. On a WordPress install where the live theme has drifted from its git
   history (confirmed repeatedly on a client project.com — see
   [[art-revisionist-repos-archived-no-reason]]), a schema-injection fix keyed
   to a specific post-meta field, template file, or post type is fragile: it
   assumes you know which code path is actually live, and that assumption is
   exactly what deploy drift breaks.
2. A more robust fix hooks `template_redirect` (priority 0) to `ob_start()`
   the FULL rendered page output, then a callback regex-extracts whatever FAQ
   (or other structured-data-eligible) markup is ACTUALLY present in the
   buffer — by stable CSS class names, not by post type or meta field — builds
   the JSON-LD from that, and string-replaces it in before `</head>`.
3. This is self-healing by construction: it doesn't matter which template
   variant is live, whether the content lives in `post_content`, a hardcoded
   PHP template, or post meta — if the visible markup pattern is there, the
   schema gets built from it; if it isn't, the hook silently no-ops. It also
   automatically tracks future content changes (item count going from 6→7 FAQ
   pairs, as this site's homepage genuinely did between tasks 775 and 858)
   with zero further code changes.
4. Guard against double-injection by checking for an existing `"@type":
   "FAQPage"` (both with and without a space after the colon) in the buffer
   before injecting — cheap and sufficient in practice.

## Architecture / Mechanism
```php
function my_schema_buffer_start() {
    if (is_admin() || (defined('REST_REQUEST') && REST_REQUEST) || wp_doing_ajax() || wp_doing_cron()) {
        return;
    }
    ob_start('my_schema_inject');
}
add_action('template_redirect', 'my_schema_buffer_start', 0);

function my_schema_inject($buffer) {
    // regex-extract question/answer pairs from stable CSS class markup
    // build $schema array, wp_json_encode it
    // str_replace('</head>', $script . '</head>', $buffer)
    return $buffer;
}
```
Key implementation details:
- `preg_match_all` with `/is` flags against the CSS-class-scoped markup (e.g.
  `<div class="ar-homepage__faq-item"><h3>Q</h3><p>A</p></div>` and
  `<details class="ar-faq__item"><summary class="ar-faq__question">Q</summary><div class="ar-faq__answer">A</div></details>`)
  — two independent patterns, since a homepage template and a topic-hub
  template can use completely different markup for conceptually the same FAQ
  content.
- `wp_strip_all_tags()` + `html_entity_decode()` + whitespace-collapse to
  clean the extracted question/answer text before putting it in JSON-LD.
- **PHP docblock gotcha**: writing `/topic/*/ pages` inside a `/** ... */`
  docblock comment breaks the file — `*/` closes the block comment mid-word
  regardless of surrounding text. Caught via `php -l` (`unexpected identifier
  "either"` on the line *after* the real problem, since the parser resumes
  reading the remainder as bare code). Reword to avoid literal `*/` inside any
  block comment, including inside a code example within a comment.

## Verification approach (used here, no live WP+DB stack needed)
Standalone PHP harness: mock the handful of WP functions the hook calls
(`is_admin`, `wp_doing_ajax`, `wp_doing_cron`, `add_action`, `wp_strip_all_tags`,
`wp_json_encode`), `eval()` just the new function block extracted from the
real file (not a re-implementation — the actual shipped code), then run
`my_schema_inject()` against REAL fetched HTML from the live pages under test
(`curl` them first). Assert: (a) correct entity count per page, (b) idempotent
on a second pass (no double-injection), (c) a no-FAQ page passes through
byte-identical. This is the same "extract just the new function block from a
larger untestable file and eval() it against a mocked WP function surface"
technique documented in
`headless-verify-wp-stm-seed-idempotency-via-fakewpdb-stub.md` — same
technique, different WP subsystem (schema injection vs. i18n DB seeding).

## Implications for Jengo
- For any future "structured data is missing" task on a WordPress site with
  known live/git drift (or even one with no known drift, as a defensive
  default): prefer parsing rendered markup by stable CSS class over depending
  on post-meta/post-type/template-file assumptions, whenever the visible
  content and the schema need to agree with each other by definition (FAQ
  schema, review/rating schema, howto schema — anything that's a direct JSON-LD
  mirror of on-page content).
- Ship it live via the WP admin Theme File Editor when the repo is archived
  (per [[art-revisionist-repos-archived-no-reason]]'s established recipe),
  AND commit the same diff to the git worktree for whenever the repo is
  unarchived — this technique doesn't replace that workflow, it's just a
  better fix to carry through it.
- This task also closes a loop the task-789 knowledge doc explicitly flagged
  as "worth revisiting": tasks 741/761/775 hit the archived-repo block and
  went straight to `needs input` without trying the Theme Editor live-edit
  route that 740/761(retry)/766/789 had already proven works for exactly this
  class of fix (a FAQPage JSON-LD hook, verbatim). Confirms the general
  lesson: always check whether a "blocked, needs input" diagnosis from an
  earlier task predates a workaround technique a LATER task in the same
  project already established, before re-applying the older diagnosis as-is.

## Update 2026-08-29 (task 952)
The "review/rating schema" generalization predicted above was confirmed: the
same technique (parse rendered markup by stable CSS class, build JSON-LD,
inject before `</head>`, guard against double-injection) was applied
verbatim to a Review + AggregateRating block sourced from a new visible
"What People Say" testimonials section, with the Review/AggregateRating
node sharing the site's existing Organization `@id` rather than duplicating
its other fields. See
[[human-override-testimonial-content-resolves-fabrication-needs-input-loop-952]]
for the content-authorization side of that task (a direct human reply
resolved the "never fabricate testimonials" blocker that had bounced 927→
941→952 back to `needs input` twice before).

## Connections to Existing Knowledge
- [[art-revisionist-repos-archived-no-reason]] — the underlying archived-repo
  block and the full technique catalog (Theme Editor, Plugin Editor, REST
  content edits) this task's fix rides on top of.
- [[wp-admin-theme-editor-live-content-fix-bypasses-archived-repo-789]] — the
  Playwright/CodeMirror recipe used to ship this live, plus the Cloudflare
  cache-busting requirement on every admin GET.
- `a client project-content-tasks-not-blocked-by-archived-repos-776.md` — the
  cookie+nonce REST-write recipe used here to remove a second, unrelated bug
  found mid-investigation: a broken FAQPage block hand-pasted directly into
  the `/topic/a client/` post's `post_content` (wpautop had inserted `<br />`
  into every line of a raw `<script>` block, rendering it as visible garbage
  text and invalid JSON — this is a content bug, not a template bug, so it
  was fixed via `PATCH /wp-json/wp/v2/b2bk_topic/32150`, not the Theme
  Editor).

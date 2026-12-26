---
title: STM metabox blind to translation rows written with external field-name convention
source: task 869em7v2z (simple-translation-manager, PR #33)
type: discovery
date_integrated: 2026-08-20
tags: [wordpress, simple-translation-manager, a client-platform, field-name-convention, metabox, sync-api]
relevance_to_jengo: recurring class of bug across STM-consuming projects — any external writer using its own field_map onto STM's shared table can silently desync from STM's own UI without ever corrupting the data
---

# STM metabox blind to translation rows written with external field-name convention

## Core Claims
1. `simple-translation-manager`'s `wp_stm_post_translations` table has no fixed schema for `field_name` — it's whatever string the writer passes.
2. STM's own metabox save handler (`PostEditor::save_translations()`) writes `post_title`/`post_content`/`post_name`/`post_excerpt` (its own `<input name="stm_translations[...][post_title]">` form field names).
3. a client Insights' sync API (`SyncRoutes.php::sync_type()`) writes the SAME table directly via `STM\API::save_post_translations()`, using its own field map `['name' => 'title', 'content' => 'content']` — i.e. `title`/`content`, not `post_title`/`post_content`.
4. Both conventions are "correct" in isolation — the mismatch only manifests where a consumer reads the raw `field_name` key and expects one specific convention.
5. `PostEditor::render_meta_box()` builds its `$translations` array straight from `get_post_translation()` (raw field_name → value) and the template only ever reads `post_title`/`post_content` — so a client-synced rows were real, correct, and permanently invisible in wp-admin, risking an editor overwriting them with blanks.

## Key Concepts
- **Shared-table, writer-defined-key pattern**: a table keyed by an arbitrary string column (`field_name`) invites exactly this class of desync whenever more than one integration writes to it with its own naming convention, and no single source of truth enforces the key vocabulary.
- **Consumer-specific normalization > shared-function normalization**: the safe fix touches only the ONE broken consumer (the metabox reader in `render_meta_box()`), not the shared `get_post_translation()` function — because that function is *also* used by `class-frontend.php`'s public-page filters, which have their own separate, independently-tracked mismatch (sibling task 869em13y1). Fixing the shared function would have silently expanded this PR's blast radius into the sibling task's scope.

## Architecture / Mechanism
```
a client sync_type() --field_map['name'=>'title','content'=>'content']--> STM\API::save_post_translations()
                                                                              |
                                                                              v
                                                              wp_stm_post_translations (field_name='title'/'content')
                                                                              |
                            +-------------------------------------------------+------------------------------------------+
                            v                                                                                            v
              PostEditor::get_post_translation()  (shared reader, raw field_name=>value)                    (same table, same reader)
                            |                                                                                            |
          +-----------------+------------------+                                                          class-frontend.php filters
          v                                     v                                                          (own separate mismatch —
  render_meta_box() [FIXED HERE, 869em7v2z]   display_language_column() [untouched, out of scope]          sibling task 869em13y1)
  falls back to title/content when
  post_title/post_content absent
```

## Implications for Jengo
- When a task names a shared table + multiple writers + "only consumer X is broken, consumer Y already works via a different path", the fix belongs at the narrowest possible layer (the one broken read site), not the shared accessor — verify by grep'ing every call site of the shared function before choosing where to patch.
- `field_map` arrays in sync/integration code (`SyncRoutes.php` and equivalents) are a fast way to find every other place a "matching" convention might silently already exist or might need auditing — grep `field_map\s*=` across the writer repo when diagnosing this class of bug.
- A metabox/admin-only bug with a data-integrity risk ("editor could overwrite real translations with blanks") is worth a regression test at the exact boundary (a row with the *other* convention's key), not just a happy-path test — the existing `PostEditorCrudTest.php` file already had the right test scaffolding (`stubTemplateEscaping()`, `render_meta_box()` output-buffer pattern) to drop two new tests into with zero new infrastructure.

## Connections to Existing Knowledge
- Sibling gap in the same table, different consumer: task 869em13y1 (`class-frontend.php`'s own frontend filter) — not yet written up as its own knowledge doc as of this integration; link back here once it lands.
- General pattern: [[stale-comment-claiming-shared-content-locates-missing-wiring]] — same underlying lesson (a write path and a read path silently disagree on a convention) though the discovery mechanism there was different (a stale comment, not a task description with file:line citations).

## Actionable Takeaways
- Before touching a "shared" data-access function to fix one broken consumer, `grep -rn "function_name("` across the whole repo first — if 2+ call sites exist and only one is broken, patch at the call site (or a thin wrapper used only there), not the shared function.
- For STM specifically: any future "field X shows blank in wp-admin but the public page/API shows it fine" bug report is very likely this exact convention mismatch — check `field_name` values directly in `wp_stm_post_translations` for the affected post before assuming a data-loss bug.

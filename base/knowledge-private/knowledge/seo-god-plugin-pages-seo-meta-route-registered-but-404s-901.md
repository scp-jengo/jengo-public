# seo-god plugin: a REST route can be listed in the route index but 404 when called

**Context:** task 901 (example.com AI-implementation-consultant positioning gap) needed a
page-specific meta description for a newly published landing page, to avoid the site's known
duplicate-meta-description bug (task 727: pages without a per-page `rwmb_meta('site_description')`
value fall back to the WP Tagline, same string used site-wide).

**Finding:** `GET /wp-json/` on example.com lists `/seo-god/v1/pages/(?P<id>[\d]+)/seo-meta`
as a registered route (seo-god plugin, same one covered by
[[ownernl-title-tag-763-pr719-review]] and friends). Calling it
(with valid WP Application Password auth) returns
a plain `rest_no_route` 404, not the expected seo-meta payload. Same failure mode family as
[[stm-registered-rest-route-missing-callback-method-silent-500-929]] (a route shown in the index
that doesn't actually work), but a different symptom (404 instead of a 500 with a hidden
annotation) — worth checking both failure shapes on this specific WP install before trusting any
`/wp-json/` route listing at face value. Root cause not diagnosed (didn't need it for this task —
the page-specific meta-description gap is already separately tracked as task 727 and out of scope
here); a future session touching seo-god's per-page SEO fields should expect such a route to need a
fix, not assume it just needs different auth or a different HTTP verb.

**How to apply:** for any future example.com (or seo-god-plugin-backed) task needing to set a
page's SEO title/meta-description via the seo-god plugin's own REST API, verify the route
responds successfully before relying on it — don't assume "listed in `/wp-json/` routes" means
"working." Fall back to the plain WP `content`/`excerpt`/theme-fallback path (as this task did)
rather than blocking positioning-content work on this pre-existing, separately-tracked bug.

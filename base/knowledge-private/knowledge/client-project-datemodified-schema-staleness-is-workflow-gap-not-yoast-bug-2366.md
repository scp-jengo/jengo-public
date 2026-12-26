# a client project.com dateModified schema staleness is a workflow gap, not a Yoast bug (task 2366)

## Finding

Task 2366 assumed a Yoast/WordPress config bug: WebPage `dateModified` on a client project.com's
homepage, /about/, and /trainings/ was stuck 8-14 months in the past despite several confirmed
real SEO fixes shipping to those exact pages since (Course schema #765, meta description #797,
a redirect fix, CSP/WAF header rollout #1668/#1669).

Cross-checking the WP REST API (`wp-json/wp/v2/pages/{id}`) against the live JSON-LD proved the
opposite: `modified_gmt` for all 3 pages matched the schema's `dateModified` exactly, for every
page checked. WordPress and Yoast are both working correctly - `dateModified` reflects the real
`wp_posts.post_modified` column, which only changes when the post row itself is saved.

## Root cause

The fixes that "should have" bumped the timestamp were shipped as code-level changes - theme/
plugin filters (schema injection, meta description override) or server/WAF-level config (CSP/
XFO/XCTO headers, Cloudflare) - none of which touch the WordPress post row for the affected
page. So the page's real SEO signal changed, but WordPress has no way to know that, and neither
does Yoast.

## Generalizable pattern

Any WordPress site where SEO/content fixes are implemented via code (functions.php filters,
theme overrides, server config) rather than a direct wp-admin content edit will show this same
staleness - it is not a client project-specific and not a one-off bug to "fix" in WordPress. The
correct fix is procedural: when a code-level change is SEO-relevant, also touch/re-save the
affected page via the REST API (PATCH with its own existing `content.raw`, which WordPress
accepts as a real edit and bumps `modified`) as part of shipping that change.

## Reuse

Before assuming a `dateModified`/`post_modified` mismatch is a caching or plugin bug on any WP
site, cross-check `wp-json/wp/v2/{pages|posts}/{id}` `modified_gmt` against the live JSON-LD
first - if they match, the "staleness" is almost certainly this workflow gap, not a technical
bug, and the fix is a re-save step, not a plugin/config change.

## Related

[[a client-wp-admin-bypass-869ecnny6-merged-undeployed]] and
[[a client-wordpress-sync-create-proposals-blank-oldvalue-869em90rc-refined]] are other cases
where a WordPress site's displayed state diverged from what a direct code/API change had
actually done to it - same family of "code touched the site but not through WordPress's own
save path" gap.

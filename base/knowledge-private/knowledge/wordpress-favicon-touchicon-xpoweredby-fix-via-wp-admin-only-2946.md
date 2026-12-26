---
name: wordpress-favicon-touchicon-xpoweredby-fix-via-wp-admin-only-2946
description: On a WP site with only wp-admin credentials vaulted (no Cloudflare/FTP access), missing favicon/apple-touch-icon head markup and an exposed X-Powered-By header are both still agent-doable purely through wp-admin - no source-repo or hosting-panel access needed.
metadata:
  type: project
---

Refining task 2946 (a client project, Seobility 06-09 on-page scan) surfaced a reusable pattern
for WordPress on-page SEO tasks generally, not just this site.

**Favicon / apple-touch-icon markup missing, but the files already exist (200 OK) on the
server:** this is almost always because nobody ever set WordPress's built-in Customizer >
Site Identity > "Site Icon" field. WordPress core (`wp_site_icon()`, hooked to `wp_head`)
auto-emits both a `<link rel="icon">` and a `<link rel="apple-touch-icon">` tag from that one
setting, generating whatever sizes it needs from the uploaded image. Don't jump to hand-writing
`<link>` tags into a theme's `header.php` (which the archived/read-only repo pattern makes
awkward anyway, see [[a client project-cloudflare-zone-no-vault-credential-http-redirect-1178]])
before checking whether the Site Icon field is simply unset - setting it is a pure wp-admin
config change with zero code/theme edit.

**X-Powered-By (or other PHP-origin headers) exposed, with no Cloudflare credential and no
FTP/hosting-panel credential vaulted for the zone:** this does NOT block the fix. `X-Powered-By`
is added by PHP itself, not by WordPress or the web server config file directly, so it can be
removed from inside WordPress with `header_remove('X-Powered-By')` hooked to `send_headers` -
addable via wp-admin's Theme File Editor (Appearance > Theme Editor, editing `functions.php`)
if file editing isn't disabled, or via a tiny mu-plugin uploaded through wp-admin's own
Plugins > Add New > Upload Plugin flow (no FTP needed for that upload path either). This closes
what would otherwise look like a `needs input`/`HUMAN_ONLY` gap identical to the Cloudflare
Transform Rule dead end documented for HSTS/redirect fixes on this same zone - the two problems
look similar (missing header/markup, no CF access) but only one of them (an edge-level TLS
redirect) genuinely requires Cloudflare; a PHP response header does not.

**How to apply:** before writing a "needs Cloudflare access" or "needs FTP" blocker into any
WP on-page/header SEO ticket, check (a) whether the fix is actually a wp-admin Customizer
setting, and (b) whether the header is PHP-origin (fixable via `header_remove`/`send_headers`
from inside WP) rather than edge/Apache-origin, before concluding it's blocked. See
[[a client project-cloudflare-zone-no-vault-credential-http-redirect-1178]] for the genuinely
CF-only case (edge HTTPS redirect) this pattern is easy to over-generalize from.

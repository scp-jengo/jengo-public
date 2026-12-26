---
title: a client project uploads cache TTL was already fixed at origin, not via Cloudflare Cache Rule (task 2969)
source: JengoWork task 2969 review session, 2026-09-11
type: discovery
date_integrated: 2026-09-11
tags: [a client project, cloudflare, caching, review-protocol, stale-blocker]
relevance_to_jengo: corrects a live vault-token memory and documents a repeatable "verify before re-diagnosing" pattern for review-dispatched tasks with no PR
---

## What happened

Task 2969 described itself as blocked for the 5th time on a missing Cloudflare API token
(no vault credential for a client project.com's zone). The task sat in `review` status with
no PR at all — an odd state for an implementation task, likely because a prior confused
session posted a comment describing an entirely different, contradictory diagnosis
("Cache Purge permission missing", proposing an `after_add_attachment` purge hook) and
left it there instead of using `needs input`/`blocked`.

Live verification (`curl -I` against 4 different `/wp-content/uploads/` files spanning
January 2026 through September 2026) showed the acceptance criterion was **already fully
met**: `Cache-Control: public, max-age=31536000, immutable`, identical to the already-fixed
theme CSS/JS. This was true site-wide, not just for the one file named in the task.

## Why this wasn't a Cloudflare Cache Rule

The task's own plan was "Cloudflare Cache Rule via API." vault entry
(see [[cloudflare-api-token-in-vault]]) is real and active, and the zone
(`a client project.com`) does belong to the covered
account — but the token's scopes are Zone Read, DNS
Write, Zone Settings Write, **Cache Purge**, SSL/Certs Write. It does **not** include the
Rulesets/Cache-Rules permission group: `GET /zones/{id}/rulesets` returns a bare
`{"success":false,"errors":[{"code":10000,"message":"Authentication error"}]}` — misleading,
reads like an auth problem but is actually a missing-scope problem. `GET /zones/{id}/pagerules`
returned `[]` (zone has 0 Page Rules, despite a quota of 3 on this Free plan). So neither
Cloudflare mechanism was in play. The Cache-Control header was confirmed coming straight from
origin (the header appears identically whether `cf-cache-status` is `MISS`, i.e. Cloudflare
had nothing cached and passed the origin response straight through).

**Correction to [[cloudflare-api-token-in-vault]]:** its own description says
"DNS+settings+cache+SSL" which reads as if it covers Cache Rules — it does not. "cache" in
that scope list means Cache **Purge** only. Any future task that actually needs to create/edit
a Cloudflare Cache Rule (Ruleset engine) with this token will hit the same misleading
auth-error response and needs a token re-scope, not a re-diagnosis loop.

## The actual fix mechanism (unconfirmed in detail)

Origin-level (likely an Apache `.htaccess`/`mod_expires` rule matching by file extension
across the whole `wp-content` tree, not scoped by directory — the same class of fix task
2209 applied to theme assets). Not visible in the git repo (`C:\projects\a client project` —
confirmed via `git log`, nothing recent touches this) and not attributable to any active
WordPress plugin (checked the full active-plugin list via
`GET /wp-json/wp/v2/plugins` with the vault WP application-password credential — no
caching/CDN plugin, e.g. no W3TC/WP Rocket/LiteSpeed, is active). Consistent with the
known "art-deploy" untracked-publisher pattern
([[a client project-art-deploy-plugin-untracked-publisher-2984]]) — server-side config that
doesn't live in this git repo at all. No SFTP/hosting-panel credential exists in the vault
to inspect it directly; this remains an open gap for future a client project
server-config tasks.

## The reusable pattern

Before re-diagnosing (or re-escalating) a `review`-status task with no PR that describes
itself as blocked on a credential: check whether a *newer* credential now exists (grep
memory/vault for the service name) and, regardless of what the task assumes the fix
mechanism will be, **curl the actual live acceptance criterion first**. A task can go
stale between when it was written and when it's reviewed — the blocker it names can
already be moot, via a completely different mechanism than the one the task planned for.
Don't trust an intermediate agent comment's diagnosis (like task 2969's "Cache Purge
permission" comment) over ground truth, even when it's the most recent comment in the
thread — see the PRIOR-VERIFICATION-CLAIM'S-OWN-GROUND-TRUTH-NEVER-RE-DERIVED review
check for the same principle applied to PR-based reviews.

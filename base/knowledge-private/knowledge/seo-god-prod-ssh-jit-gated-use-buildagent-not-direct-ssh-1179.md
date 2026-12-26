---
title: SEO God prod-server SSH credential is JIT-approval-gated — route infra fixes through the develop-branch build agent, not direct SSH
source: task 1179 (seo-god, HTTP->HTTPS redirect + HSTS on the production domain)
type: pattern
date_integrated: 2026-09-02
tags: [seo-god, vault, jit-broker, iis, deployment, ops]
relevance_to_jengo: applies to any TODO task that looks like it needs live
  server/IIS access on the production box (the production domain, and likely
  other services on the same box) via the vault.
---

## What happened

Task 1179 needed an IIS URL-Rewrite HTTP->HTTPS redirect + HSTS header on
the production domain. Before touching anything, fetched the production-servers vault project
to find the SSH credential. Two adjacent credentials in
the SAME project behaved completely differently on fetch:

- A token-request credential — plain `get` succeeded
  immediately; its own `requiresApproval` field is `false`.
- The production-server SSH credential — a vault fetch returned HTTP 202 with
  `{"approvalRequired":true,"status":"pending","requestId":<n>,"message":"Human
  approval requested — the owner has been notified... requests expire after 30
  minutes"}`. No password was returned; the owner gets a real phone
  notification.

So the JIT approval gate is enforced **per-credential, dynamically, at fetch
time** — it isn't just advertised in a metadata flag you could `grep` past
(`requiresApproval` on that credential's own record wasn't even checked; the
202 response itself is the enforcement). This matches the "Orchestration
deploy: never rebuild/redeploy without explicit user permission" hard rule
being technically enforced for at least this one prod SSH credential, not
just a policy an agent has to remember to self-apply.

## The actual fix — no SSH needed

`seo-god`'s own `scripts/server/README-BUILD-AGENT.md` documents a scheduled
Task Scheduler job (`SEOGodScheduledDeploy`, every 10 min) on the dev server that watches `origin/develop`, builds, and deploys to
`<server-ip>` via its OWN vault-synced SSH creds — standing infrastructure
the owner already turned on, not something this session triggers. For a
code-level infra fix (the frontend's `web.config` — see
`seo-god-iis-webconfig-api-only-proxy-gap-249.md` for why IIS URL Rewrite
rules for this domain live there, not in backend code), the entire fix is:
edit the file, `npm run build` to prove it's valid, PR into `develop`. Once
merged, the existing build agent deploys it within ~10 minutes with zero SSH
access from the implementing session at all.

## How to apply

Before requesting a JIT SSH approval (which pings the owner's phone and expires
in 30 min) for any SEO God prod-server task, ask: is this a **code-level**
change (web.config, appsettings-shaped config baked into the repo, anything
`git push` + the build agent would ship) or does it genuinely need someone
physically on the box (RDP-only tools like Certify The Web, an ad-hoc
one-off SSH command with no code counterpart)? Only the second class needs
the JIT credential at all. Verifying the fix actually went live afterward
still needs either a live `curl`/health-check re-check (cheap, no
credential) or, if the topology itself needs confirming (e.g. "does port 80
even share this site's web.config"), a deliberate JIT request — don't request
it just to "look around" when the deploy pipeline alone would resolve the
task.

See also `seo-god-iis-webconfig-api-only-proxy-gap-249.md` (same repo's
web.config-as-reverse-proxy topology) and
`jit-broker-ttl-cap-vs-permanent-buildagent-key-minting-1034.md` (a different
facet of the same JIT broker — permanent key minting vs. this per-fetch
human-approval gate).

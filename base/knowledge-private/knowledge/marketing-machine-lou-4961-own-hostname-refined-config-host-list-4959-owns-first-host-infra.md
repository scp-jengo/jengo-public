---
title: Marketing Machine (Lou) 4961 - own subdomain refined: a config host list on top of 4959, which already owns marketing.a client project.com
source: JengoWork task 4961 (board 86) refinement, 2026-10-05; <github-org>/jengo-knowledge branch feat/4959-marketing-machine-live (draft PR #46); live DNS/IIS/Cloudflare probes
type: project
date_integrated: 2026-10-05
tags: [marketing-machine-lou, board-86, jengo-knowledge, task-4961, task-4959, subdomain, iam, cloudflare, iis, win-acme, refinement]
relevance_to_jengo: any later session on 4961, 4959, 4855 or a new product hostname for Jengo Knowledge starts from the infra facts and the scope boundary recorded here
---

# 4961: own hostname for the Marketing Machine

## Core Claims

1. **4961 overlaps an in-flight sibling, 4959, and the split is the whole refinement.** 4959 ("Deploy Marketing Machine live on
   marketing.a client project.com", from live meeting XISLND 2026-10-05) was `busy` with draft PR #46 when 4961 was refined (4961 was created
   4 minutes after 4959). 4959's branch (commit 51af01c) is backend only: `GET/POST /api/brands`, `BrandBlocksController`, the block
   definition store (so it also overlaps 4916), and `LoginHandoffService` (`POST /api/auth/handoff`, `POST /api/auth/handoff/redeem`, 60 s
   one-time codes, in memory). It has no frontend, no host-to-mode mapping, and the hostname appears only in comments. 4961 therefore owns:
   the `ProductHosts` appsettings list, the entry mode, the allow-list for hand-off return hosts, and the infra for any extra host.
   4855 already pointed at 4961 ("standalone entry on its own subdomain is a separate task"). HARD PREDECESSORS written: 4855 and 4959.
2. **The hostname is a real fork but not a blocking one.** The meeting said marketing.*; 4961 says lou-marketing.* is a working name and "the owner's
   call at go-live, make it config". Because the ticket itself makes it config, the refinement stayed `refined`; the choice went out as a
   one-letter A/B/C question (A marketing only, recommended; B lou-marketing only; C both) in the same comment as the score.
3. **Why a new host cannot just sign in:** `LoginPage.tsx` hardcodes the IAM authorize URL and client id `jengo-knowledge` and builds
   `redirect_uri` from `window.location.origin + /callback`. 4959 states the IAM client allows only knowledge.a client project.com. The client is not in
   iam-system's `DatabaseSeeder` (live data), so the allowed URIs are visible only through the IAM admin API (`/clients`); I did not verify the claim.
   The hand-off therefore sends the user through the knowledge host. Risk to design out: a hand-off that redirects to any host is an open redirect, so
   the one `ProductHosts` list must also be the allow-list, and 4959 must not grow a second list.
4. **Infra facts checked live on 2026-10-05:**
   - Zone a client project.com is on Cloudflare (NS jule/cory), status active; the Cloudflare token works (33 records). `knowledge` is an A record to
     the dev server with `proxied=false`; other product hosts are DNS only too. `marketing` and `lou-marketing` do not exist.
   - IIS site `jengo-knowledge` (C:\inetpub\jengo-knowledge) has :80 and :443 bindings for knowledge.a client project.com only; its web.config is one ARR
     rewrite to `http://localhost:5280/{R:1}`. Certificates are one Let's Encrypt cert per host from win-acme (WebHosting store, scheduled task
     "win-acme renew"); no wildcard. DNS-only records keep HTTP-01 viable.
   - The original host reaches the app: `OAuthController`, `McpController`, `MembersController` use `X-Forwarded-Host`, falling back to `Request.Host`, and
     the live `/.well-known/oauth-authorization-server` reports the knowledge host. A host-based mode can use the same read.
5. **Predecessor chain alone did not justify `needs input`** (4855 blocked, 4959 busy, 4916 todo): named as HARD PREDECESSORS and first Done-when item,
   status `refined`, per the skill rule.

## Mechanics worth keeping

- The vault CLI needs both project and credential id, and prints a `[*] ...` line before the JSON; slice from the first `{`.
  Read the secret inside the script and never print it. Cloudflare calls: `GET /zones?name=...`, then `/zones/{id}/dns_records?per_page=200`.
- JengoWork: one PUT carrying description + value + effort + risk + intent_confidence left the status at `backlog` (no auto-advance, same as 3035/3054);
  the explicit `PUT {"status":"refined"}` worked with no gate error. Always read the PUT response, not just the HTTP code.
- The description came to 2568 characters on the first draft against the 2485 cap; trimming happened in the payload script with an assert before the PUT.
- `gh auth token -u <ci-account>` returned a token that GitHub rejected for GraphQL (`gh pr view` failed with HTTP 401); `git fetch origin <branch>` and
  `git show origin/<branch>:<path>` still read the draft PR's branch, which is all a refinement needs.

## Connections

- [[marketing-machine-lou-board86-dependency-chain-and-demo-walkthrough-refinement-4858]] (the chain; 4959 is a new node beside it)
- [[marketing-machine-lou-4852-block-layer-design-14-blocks-definition-store-4916-jk-code-gaps]] (block store that 4959 also builds)
- [[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]]
- [[refinement-multi-level-foundational-dependency-vs-single-sibling-capability]]

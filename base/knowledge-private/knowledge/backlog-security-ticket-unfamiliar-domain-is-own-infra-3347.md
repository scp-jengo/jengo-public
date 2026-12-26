---
title: A backlog security-exposure ticket naming an unfamiliar domain/IP can be OUR OWN infrastructure - check the registry before treating it as external/unreachable
task: JengoWork 3347
date: 2026-09-13
---

## Pattern

A ticket reported a public dev dashboard and a Cloudflare-origin bypass exposed at an unfamiliar-looking domain and
IP. The domain name looks like an unrelated third party's, which makes a ticket like this read as "diagnose and maybe
file a needs-input asking who owns this." It was not - the IP was one of our own dev boxes (already documented in the
server quick-reference and domain map of the machine registry, with a working admin credential in the vault). The
dashboard content itself was the giveaway (it names our own services) - a security ticket that names OUR OWN service
names running on an unfamiliar-looking domain is a strong signal to check the registry before assuming the target is
external or requires a new credential.

## Why this matters for refinement

Without this check, the honest-looking move is to write the ticket as "investigate who owns the domain, may need
needs-input" - which wastes a round trip, since the actual fix path (bind dev servers to localhost / firewall to
Cloudflare ranges / stop serving the real cert on unrecognized Host headers) needs zero information about the domain's
ownership to execute. The domain-ownership question is orthogonal to fixability, and the ticket's own Fix section
already said as much ("If not ours: steps 1-3 make it harmless anyway") - refinement should trust and build on that
framing rather than re-opening it as a blocker.

## Reusable technique: cheap domain-ownership check via RDAP

For a `.de` domain, `curl https://rdap.denic.de/domain/<domain>` gives nameservers + status with
no scraping/whois-parsing needed. Nameservers on a big host's own DNS infra (e.g. `1und1.de` /
IONOS) plus a live reverse-IP match to a server WE know is on that same hosting provider is
strong circumstantial evidence of "stale DNS from a previous tenant of a reassigned dedicated
IP," a common and legitimate condition on IONOS/1&1 VPS/dedicated IP pools - not proof of
malicious intent or a domain we need to chase down further.

## Reuse

Before writing a `needs input` / ownership-investigation ticket for any external-looking
domain/IP named in a security or exposure report: grep the machine registry for the IP
first. A hit means the "external" framing is wrong and the task is directly actionable.

---
title: OAuth: PKCE and exact redirect matching cover different attacks; check which app served the logs before pinning rules
type: pattern
tags: [security, oauth, pkce, redirect-uri, review]
---

# OAuth hardening notes from a security-scan refinement

## Core claims

- A scan flagged: PKCE verified only when a challenge was supplied, redirect checked by scheme and host suffix, and unknown client ids re-admitted. All three were confirmed in code.
- The scan's fix ("match the redirect exactly against the registered URI") could not be applied literally: the client registry was in memory and the service self-deploys, so every release wipes it while connector clients keep their client id. Re-admission is load-bearing. The spec kept it and pinned the callback by exact registered URI when known, by a short list of known shapes when not.
- PKCE and exact redirect stop different attacks. PKCE stops redeeming a code leaked from someone else's flow. It does nothing when the attacker starts the flow with their own challenge and a redirect to a page they can read on an allowed host; only the exact redirect closes that. Do both.

## What access logs showed

- Some large connector clients use a callback id that differs per connector (a static exact list would break them); others have a fixed callback. A pattern pinned as legitimate in an existing test never appeared in the logs.
- Recent traffic was all S256, so mandatory PKCE was safe for live clients.
- Trap: a naive grep over all server logs showed requests without a code challenge, from an older connector flow, which would have argued against mandatory PKCE. One hostname can front two connectors, so identify which application served the log lines before deriving a rule from "what clients do".

## Dynamic client registration

A scan overstated: the client table was already capped (oldest evicted) and redirect URIs were host-allowlisted. The real gap was no body or field length limit and a spoofable client display name on the consent page (HTML-encoded, so not XSS). When a scan says "bound the table", grep for an existing cap first; the gap is often per-entry size, not entry count.

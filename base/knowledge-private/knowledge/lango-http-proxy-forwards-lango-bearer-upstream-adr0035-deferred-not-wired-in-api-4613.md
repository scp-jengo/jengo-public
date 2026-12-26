---
name: lango-http-proxy-forwards-lango-bearer-upstream-adr0035-deferred-not-wired-in-api-4613
description: A proxy that forwards the caller's Authorization and Cookie headers upstream can leak a live credential when the same token is also the data-plane identity; refinement resolved the fork as a global strip, with per-target opt-in and broker injection split into follow-ups.
metadata:
  type: project
---

Task 4613 (Lango board 64), refined 2026-09-30. A header allowlist for the HTTP proxy forwarded Authorization and Cookie upstream, an earlier ADR had deliberately deferred that, and tests asserted the forwarding. Because the admin-API token also served as the data-plane identity, the forwarded bearer was a live credential. A sibling component (the MCP upstream) already documented the opposite rule.

**Key fact:** the proxy was not registered in the API host, so the problem was latent (same pattern as [[lango-observe-notenforced-proceed-rule-unsafe-for-own-authority-peps-intent-api-4610]] and [[lango-dotnet-dollar-anchor-trailing-newline-exact-deny-glob-4611]]: much data-plane code is unwired, so scan severities can overstate today's exposure). That made a global strip safe; per-target opt-in and broker injection were split into follow-ups.

**Lesson:** a proxy should never forward the credential it authenticated with; if an upstream needs a credential, inject one scoped to that upstream.

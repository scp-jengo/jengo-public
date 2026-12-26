# MCP OAuth: PKCE made mandatory and redirect matched exactly (refined, 2026-10-19)

Security-scan intake (low). Refined to a spec; the one trade-off (redirect rule for clients re-admitted after a restart) is written
into the spec with a default.

## Core Claims

- The scan's three claims (PKCE verified only when a challenge was supplied, redirect check by scheme and host suffix, unknown
  client ids re-admitted) were confirmed against the code at refinement time.
- The scan's suggested fix ("match the redirect exactly against the registered URI") cannot be applied literally: the client
  registry is in memory and the service self-deploys, so every release wipes it while connector clients keep their client id.
  Re-admission is load-bearing. The spec keeps it and pins the callback by exact registered URI when known, by a short list of
  known shapes when not.
- PKCE and exact redirect cover different attacks. PKCE stops redeeming a code leaked from someone else's flow. It does nothing
  when the attacker starts the flow themselves with their own challenge and a redirect to a page they can read on an allowed
  host; only the exact redirect closes that. Do both.

## What the access logs showed (the useful part)

- Real callbacks of the large connector clients: one client's callback id differs per connector (so a static exact list would
  break it), another has a fixed callback. A pattern pinned as legitimate in an existing test never appears in the logs.
- Recent connector traffic was all S256, so mandatory PKCE is safe for the live clients.
- TRAP: a naive grep over all server logs showed requests with no code challenge, from a different, older connector flow. That
  would have argued against mandatory PKCE. Wrong app: one hostname can front two connectors, so identify which app served the log
  lines before pinning a rule from "what clients do".

## Actionable Takeaways

- Before pinning an OAuth redirect/PKCE rule from observed client behaviour, find out which application actually served the log
  lines.
- Capture the generated description body in a variable and check its length before the PUT; it stopped an over-cap description
  before any write.
- Follow-up (not filed): the same optional-PKCE gap in sibling OAuth implementations, and token lifetime / revocation.

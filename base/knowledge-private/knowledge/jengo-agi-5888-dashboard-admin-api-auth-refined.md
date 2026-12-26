# Authentication without authorization on an admin dashboard (refined, 2026-10-19)

Refined to a spec. The gate middleware checked only that the user was authenticated, with no role or subject check. Precedent
allow-lists already existed elsewhere, so the spec reuses that pattern with a new operators allow-list key.

Non-obvious: the unprotected-paths list and the loopback bypass share the trust boundary, so a new gate must leave
machine-to-machine paths and loopback tool calls working. Empty-list behaviour (fail-closed lockout vs fail-open) must be
explicit.

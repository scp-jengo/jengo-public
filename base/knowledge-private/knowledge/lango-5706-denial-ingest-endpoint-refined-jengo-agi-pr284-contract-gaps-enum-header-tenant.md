# Lango 5706: first-party denial ingest endpoint refined, and the client (Jengo AGI PR #284) was written against a server contract that does not exist

**Date:** 2026-10-17 - **Project:** Lango (JengoWork board 64) - **Type:** refinement (backlog -> refined, V13 / E8 / U5, IC 76, risk 45)

Task: add a first-party ingest endpoint to the security-events store so Jengo AGI's denial forwarder reaches it. The ticket's own
notes (tenant from caller, recompute flags, idempotent Id, run the SLO) all verified against the develop branch. Three client/server
contract gaps the ticket did NOT name, all found by reading the client's payload against the server types:

- **Enum drift.** The client's denial-class enum claims to match the server schema but has more members than the server enum. With a
  string-enum converter that also accepts integers, an unknown NAME is a 400 while an unknown NUMBER silently becomes an undefined
  enum value. Spec: add the missing members at the end (plain int column, no migration) and validate with `Enum.IsDefined`.
- **Header name.** Client and server disagreed on the name of the API-key header, so every call would be rejected even with the
  endpoint live.
- **Tenant id.** The client sends a tenant id that will not equal the server's. So "tenant from the caller" must mean IGNORE the body
  tenant, not reject a mismatch (rejecting would refuse all of the client's traffic).

Design points worth reusing for any ingest endpoint on a multi-tenant store:

- If the event Id is a GLOBAL primary key (not per tenant), idempotency has to look up (tenant, Id) and also catch the unique-key error
  on insert (concurrent resend); an Id that exists in ANOTHER tenant must answer 409 without returning data.
- A route-switch rule over prior events in an action chain must only consider events earlier than the incoming one: an async
  best-effort client can post out of order, so a late event 1 would otherwise be falsely flagged by an early event 2.
- A handler that wants a lease id from the proxy caller needs another lookup for a first-party reporter that has none (for example via
  the agent session binding).
- A permission is only half the grant: seeded policies cover the admin role, so the reporting service principal needs its own policy
  and key in the tenant (deployment step, not code).

Reuse: when a ticket says "client X posts to route Y", diff the client's payload type, enum, header and tenant source against the server
before writing the spec; the three client gaps above were invisible from the ticket text.

Same family: the gate authorises the action in the caller's tenant, the handler must still bind the resource to it.

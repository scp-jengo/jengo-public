# New cross-project/cross-tenant endpoint sitting outside an established ownership choke point

## Pattern

Seen in review (September 2026): a new route deliberately needs to read or list across every tenant/project (a "service integration" endpoint meant for one trusted caller, a backend polling another service server-to-server) was added as a bare top-level route with **no filtering and no caller check** in its handler body. The same codebase already had TWO established, correct patterns for exactly this problem:

1. A "central choke point" middleware that gates every `/projects/{id}/...` request through an ownership check, but matches on URL SHAPE, so a route with a different shape (no `{id}` segment, or a different path prefix) is invisible to it, silently.
2. A sibling list-all route that explicitly filters results to the caller's own records in its own handler, with a comment stating why: listing is where knowing an id stops being a precondition for the choke point's gate.

The new endpoint reused neither pattern. It required *some* valid authentication to pass the outer middleware, but performed no authorization check distinguishing "the trusted service" from "any other logged-in user". The endpoint's own doc comment described correctly why the cross-project view exists, but that description was never turned into an actual "only that caller" check.

Nothing in the test suite caught it: the tests covered "no token is rejected" and "correct service token returns the right data", but never "valid ordinary user session, no service token, must be refused".

## Why this recurs

A codebase that has painstakingly built per-resource row-level authorization creates an implicit assumption that "authenticated" already means "authorized for MY data only" everywhere. A genuinely new kind of route, one that intentionally needs to see across every tenant for a legitimate integration reason, breaks that assumption in the other direction: it needs LESS restriction on which records it can see, but MORE restriction on WHO can call it. Implementers focus on wiring the cross-tenant query correctly (the novel part) and reuse the generic auth gate as if it were sufficient.

## Detection checklist for reviews

Whenever a diff adds a route that intentionally reads across every project/tenant/user (a service-integration list endpoint, an admin/ops dashboard route, a cross-tenant search):

1. Find the codebase's own per-resource ownership/authorization choke point (usually a shape-matched middleware or a per-handler helper call).
2. Check whether the new route's URL shape actually falls inside that choke point's match pattern. A route with a different prefix/shape silently bypasses it, with no error and no test failure.
3. If it falls outside, the new route's OWN handler must independently restrict WHO can call it (a role check, a service-token-only gate, a claims check). Reusing the generic "is this caller authenticated at all" gate is not sufficient once the payload spans multiple tenants' data.
4. Look for a sibling list-all endpoint in the same file for the correct reference pattern; the fix is very often already established nearby.
5. Check the new route's tests for a case using a VALID-BUT-WRONG-PRINCIPAL credential (an ordinary user's real session, not just "no auth" and "the intended service token"). A suite that only varies "no auth vs. correct auth" cannot catch this class of bug by construction.

## Fix direction

Gate the endpoint on an explicit "this is a trusted service call" flag that the request pipeline already carries for the ownership check, and refuse everything else. The endpoint's entire reason to exist is the trusted service's cross-tenant view; an ordinary human already has the correctly scoped per-resource route for their own data.

## Cross-references

Related but distinct from the "child id not scoped to parent" review pattern (a missing WHERE-clause scoping a child resource to its validated parent inside an ownership check already in place). This one is a brand-new ENDPOINT that never had any tenant-scoping mechanism applied at all, because its correct behavior (see across every tenant) looks identical to a bug (forgot to scope) until you check WHO is allowed to call it.

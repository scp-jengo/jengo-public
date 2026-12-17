---
title: A new cross-tenant endpoint added outside the established ownership choke point
type: pattern
---

# A new cross-tenant endpoint added outside the established ownership choke point

In review: a new route that deliberately lists or reads across every tenant or project (a service-to-service endpoint meant for one trusted caller) was added as a bare top-level route with no filtering and no caller check. The codebase already had two correct patterns for this problem:

1. A central middleware that gates every `/projects/{id}/...` request through an ownership check, but matches on URL shape, so a route with a different shape is invisible to it.
2. A sibling list-all route that filters results to the caller's own records in its handler.

The new endpoint reused neither. It required some valid authentication but nothing distinguishing "the trusted service" from "any logged-in user". Its doc comment correctly explained why the cross-project view exists, but never turned that description into an actual "only that caller" check. Tests covered "no token is rejected" and "the service token works" but not "another authenticated user is rejected".

Review rules: for every new route, ask which choke point is supposed to protect it and whether its URL shape actually matches it. A cross-tenant endpoint needs an explicit caller authorization (a dedicated service identity or role), and a test that a normal authenticated user gets 403. A doc comment is not a control.

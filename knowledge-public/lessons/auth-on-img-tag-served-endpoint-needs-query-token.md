---
title: Adding auth to an endpoint served via <img> tags needs a query-string token, not a bare [Authorize]
type: pattern
tags: [security, aspnetcore, authorization, path-traversal]
---

# Media endpoints: path traversal plus missing auth, and the <img>-tag header constraint

## Core claims

1. Typical finding: image-serving actions build a filesystem path with `Path.Combine()` straight from route parameters, with no traversal check, on an anonymous controller. Confirm by reading the code, not just the scan output.
2. A naive "just add `[Authorize]`" breaks the feature. If the frontend renders images via `<img src>` and auth is a bearer token in a header, the browser cannot attach that header, so every legitimate image fails. Before adding `[Authorize]` to any media or download endpoint, check how the frontend requests it (`<img>`/`<video>`/`<a download>` versus an authenticated `fetch()`).
3. Standard fix: handle `OnMessageReceived` in the JWT bearer events to read a short-lived token from the query string for specific routes (the same technique used for SignalR over WebSockets). Share that mechanism across endpoints instead of each fix building its own.
4. Fix traversal and authorization together. Fixing only traversal leaves the endpoint anonymous; fixing only auth lets one project's caller read arbitrary files via `..`.
5. An authorization attribute named like a project-access gate may enforce membership for only one role (for example an early pass-through for all internal roles). Read the implementation before relying on it.
6. A well-built sanitising helper with zero callers is unused infrastructure, not an established convention.

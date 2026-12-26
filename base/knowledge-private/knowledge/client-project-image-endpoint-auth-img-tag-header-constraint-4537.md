---
title: Fixing auth on an <img>-tag-served endpoint needs a query-string token, not a bare [Authorize] - plus a project-access attribute may only gate one role
source: JengoWork refinement of a security-scan intake finding (path traversal + missing auth on a media endpoint)
type: discovery
date_integrated: 2026-09-30
tags: [security, refinement, aspnetcore, authorization, path-traversal]
relevance_to_jengo: One distinct refinement shape for a security-scan batch; the <img>-tag constraint and the role-conditional enforcement gap are both reusable beyond one finding.
---

# Path traversal + missing auth on an image endpoint: the fix needs a query-string token, and check what the enforcement attribute actually enforces

## Core Claims

1. A typical finding of this class: image-serving actions build a filesystem path with `Path.Combine()` straight from route parameters and read the bytes with no traversal check, on a class marked `[AllowAnonymous]` with no per-method override. Confirm by reading the code, not just the scan output.
2. **A naive fix ("just add `[Authorize]`") would break the feature.** The frontend renders these images via plain `<img src=...>` tags. If the app's auth is a JWT bearer token in a header (no cookie session), a browser's `<img>` request cannot attach a custom `Authorization` header, so gating the routes with a normal `[Authorize]` makes every legitimate image fail to load. Before recommending `[Authorize]` for ANY media/file-download endpoint, check how the frontend consumes it (`<img src>`/`<video src>` vs an authenticated `fetch()`); the two need structurally different auth mechanisms.
3. The standard fix for this conflict: extend the existing `JwtBearerEvents` with an `OnMessageReceived` handler that reads a token from the query string for the specific routes that need it, and have the frontend embed a short-lived token in the image URL. It is a well-established ASP.NET Core pattern (the same technique is used for SignalR hub auth over WebSockets, which also cannot send custom headers).
4. **A project-access attribute may only enforce project membership for one role.** In the case seen, its very first check was a pass-through for every role except the external one, so internal staff roles were trusted org-wide. That looks, from the attribute's name and doc comment, like a general "does this user have access to this project" gate, and it is not. Applying it to a new endpoint while expecting it to block cross-project access for internal roles will be wrong. Read the actual implementation for role-conditional bypasses before relying on such an attribute.
5. A well-built path-sanitisation helper that exists in the repo but has ZERO callers is unused infrastructure, not an established pattern. Grep for real callers before citing it as "the convention already in use"; an intake finding's phrasing can overstate this.

## Key Concepts

- Path traversal and missing authorization are INDEPENDENT fixes that both need to ship together: fixing only the traversal leaves the endpoint anonymously reachable (an IDOR-style risk if IDs are guessable); fixing only the auth still lets an authorized caller for one project read arbitrary files via `..` in the filename.
- This was the fifth distinct fix shape in a security-scan batch (missing authorize, insecure default fail-fast, CORS policy swap, delete-not-gate for a debug endpoint, and this one), and the only one with a real architectural constraint (the `<img>`-tag header limitation).

## Second occurrence

A second, independent endpoint in the same repo hit the identical `<img>`-tag/bearer-token conflict (frontend thumbnails rendered from that route in several places). That endpoint already had correct path-traversal protection, so only the missing authorization needed fixing. The refinement reused the SAME query-string-token extension rather than each task building its own copy: whichever PR lands first adds the shared mechanism, the second consumes it. Two occurrences within one batch suggests checking for this shape on ANY `<img>`/`<video>`-serving finding.

## Actionable Takeaways

- Before speccing `[Authorize]` as the fix for a file/media-download finding, check how the frontend requests the resource. `<img>`/`<video>`/`<a download>` tags cannot send custom headers; the fix needs a query-string or cookie-based token.
- Do not assume a project-access attribute enforces access for every role because its name says so.
- A helper class existing in the repo is not evidence it is an established, proven pattern.

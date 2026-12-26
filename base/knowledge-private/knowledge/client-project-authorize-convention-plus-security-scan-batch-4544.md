---
title: "ASP.NET auth convention map: base-controller [Authorize] plus a project-scoped attribute, and when each fix shape applies"
source: Tasks 4544 and 4543 (JengoWork board 43, a client project), security-scan intake findings
type: discovery
date_integrated: 2026-09-29
tags: [security, authorization, a client project, aspnetcore]
relevance_to_jengo: Reusable auth-convention map for any future "no [Authorize]" finding on this kind of repo.
---

# An authorization convention, and how to choose the fix shape for a missing-[Authorize] finding

## Core Claims

1. A controller extending `ControllerBase` directly with no `[Authorize]` anywhere in the file is the typical shape of a missing-auth scan finding. Read the whole controller before judging: the fix depends on what the actions touch.
2. In this codebase most controllers extend a shared store base class with a class-level `[Authorize]` (JWT bearer scheme). A handful add `[Authorize]` directly on `ControllerBase` instead. Project-scoped resources additionally get an `[AuthorizeProjectAccess]` attribute, which reads a `projectId`/`id`/`topicId` from route/args/query and checks it against the caller's project list.
3. An entity with NO project id field is a global catalog entity, not part of the multi-tenant project system. The correct fix for a finding about such an entity is a plain `[Authorize]`, never `[AuthorizeProjectAccess]`, unlike a project-scoped controller, which needs both.
4. A repo-wide sweep (`grep -c "\[Authorize\|\[AllowAnonymous"` per file, filtered to controllers extending `ControllerBase` directly) is the cheap way to find siblings. A CSRF-token-issuing endpoint is typically intentionally anonymous (the caller needs the token before it can authenticate), so it is a likely false positive for the pattern: leave it to a human to judge, do not assume either way.
5. Findings from one scan batch can look identical but need different fix shapes. A sibling controller whose every action took a `topicId` route parameter turned out to need the FULL `[Authorize]` + `[AuthorizeProjectAccess]` gate, because `topicId` there really is a project identifier. Do not assume a same-batch sibling needs the identical fix without checking the target entity/parameter for a project-id concept first.

## Key Concepts

- Two independent, both-correct auth patterns coexist (base class vs. bare `[Authorize]` on `ControllerBase`). A missing base-class inheritance is not itself the bug; check whether the class needs the base class's members before deciding.
- Check the target entity's own fields before assuming project-scoping applies just because a sibling finding needed it.
- No frontend caller of the controller means no legitimate caller whose auth header needs adding, which simplifies Done-when/how-to-test: only the gap itself needs closing.
- **`[AuthorizeProjectAccess]` is not a drop-in fix for any `ControllerBase`-direct controller.** It requires the controller to expose a `Projects` property (the attribute checks for the base class, else reflects for a property by name). Putting it on a bare `ControllerBase` controller without that property would 403 every request (the filter's null-service branch always forbids), not silently no-op. The sibling controller needed a base-class change plus wiring `IConfiguration` into its constructor before the attribute could work at all.

## Actionable Takeaways

- On any missing-`[Authorize]` finding: check whether the target entity/route parameter has a project-id concept before deciding between plain `[Authorize]` and the full gate; do not default to either shape.
- Before recommending `[AuthorizeProjectAccess]`, confirm the controller can expose a `Projects` property (it already extends, or can be changed to extend, the store base class); otherwise the attribute 403s everyone, not just unauthorized callers.
- Same lesson as a sibling note on another product: grep the whole file/controller family before treating one endpoint as isolated (there for `[AllowAnonymous]` overrides, here for a controller missing `[Authorize]` entirely).

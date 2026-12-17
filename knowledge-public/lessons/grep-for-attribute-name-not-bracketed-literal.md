---
title: Grep for an attribute's bare name, not its bracketed short form
type: lesson
tags: [engineering, review, process]
---

# Grep for an attribute's bare name, not its bracketed short form

While re-verifying a security audit's "controllers without [Authorize]" finding, a grep for the literal `\[Authorize\]` reported six controllers as unprotected, which looked like a regression. They used the fully qualified form `[Microsoft.AspNetCore.Authorization.Authorize]`, which compiles to the same attribute but does not match the short literal.

A review that greps a security attribute's bracket syntax can produce a false "missing protection" verdict on exactly the reviews where a false alarm is costly. Search for the bare name (`Authorize`) without brackets, then confirm each hit is the attribute and not prose or another symbol. For the real answer, prefer reflection or a test that enumerates endpoints and asserts authorization metadata.

---
title: To unit-test a gate inside a minimal-API inline lambda, extract the condition into a public static helper
type: pattern
tags: [aspnetcore, minimal-api, testing]
---

# Testing a gate condition without a WebApplicationFactory

A test project had no `WebApplicationFactory` or `TestServer` anywhere: its tests were pure static-function unit tests, EF in-memory service tests, and endpoint-metadata reflection tests that inspect routes and authorization policies without invoking the request delegate. A task needed a new language-availability gate (with an exception for enrolled participants) inside an audio endpoint's GET handler, mirroring an inline check elsewhere.

An HTTP-level test would have needed scaffolding the repo did not have: a factory, `HttpContext.User` claims, a seeded database with several rows, and for the positive case a real file on disk so the flow does not 404 for an unrelated reason.

## Pattern

Pull the interesting condition out into a small `public static` predicate on the endpoints class (inputs: the entities or strings the condition needs; output: a bool or an early-return decision), call it from the lambda, and unit-test the predicate directly. The production path calls the same helper verbatim, so the tests prove the gate logic quickly (five tests, under a second) without proving the HTTP plumbing.

If a task later asks for genuine HTTP-level integration tests across the repo, that is a separate infrastructure task (introducing a test host for the first time), not something to bootstrap ad hoc inside a small gate addition.

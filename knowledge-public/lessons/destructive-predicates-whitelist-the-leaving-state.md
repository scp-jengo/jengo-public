---
title: Destructive "customer left" predicates must whitelist the leaving state; image-baked scripts do not reach existing nodes
type: pattern
tags: [review, safety, fail-closed, enums, deployment]
---

# Whitelist the leaving state, not the staying states

A lifecycle service decided whether to delete a customer's resources. First version: return "do not release" if any subscription is `active` or `suspended`, and release if any is cancelled. That is fail-open for every status the author did not list. The codebase already had a third status (a paid plan awaiting activation), and the header comment listed only three. A cancelled plus pending plan switch would have released a live account.

Rule: for any step that deletes customer data, the predicate is "all evidence says gone" (`count > 0 && all cancelled`), never "none of the states I know of mean staying". A comment listing an enum is a claim to grep against: search the repo for the real value set.

Verification trick: to prove a regression test guards the change, restore the original predicate from `git show HEAD:<file>` rather than a hand-written approximation (a hand-made "mutation" changed the semantics and falsely passed), and confirm the test fails.

## Scripts baked into a machine image only reach new machines

When a change spans an image-installed script and an orchestrator that calls it with a new flag, every machine created before the change rejects the call. Here it failed closed, but nothing documented it. Review checklist: what do already-running nodes have, and does the failure mode stay safe? Also check `|| true` on any step that produces the only copy of data (archive before delete): a swallowed failure silently voids a retention promise.

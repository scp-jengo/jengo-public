---
title: Validating the response after the side-effecting step makes `retryable: true` false
type: lesson
tags: [engineering, review, process]
---

# Validating the response after the side-effecting step makes `retryable: true` false

A gateway added a strict response contract in front of a pipeline that already acts: the assistant is called, a gate executes the mutation (or creates an approval), the answer is mapped, and only then validated. When validation failed it returned `502` with `retryable: true`, and the spec told clients it was safe to retry with the same request id. Both statements are false once the gate has acted: the gateway kept no state per request id, so a retry runs the assistant and the gate again, and the validation failure is detected only after the executor ran. A throwaway test showed one executed action plus a retryable 502, so a spec-following client would run the change twice.

How to spot it in review:
1. Find where a newly added validation of an upstream answer sits relative to the first side effect. Validation after the effect can only report, not prevent.
2. Search for "retryable" or "safe to retry" and ask what idempotency key really backs it (an id echoed in a header is not one).
3. Reproduce with a fake upstream that violates the contract in a way its DTO still deserialises (an empty string in a required field is enough).

Fixes: validate or normalise proposed actions before the gate, and either store the outcome per (user, request id) and replay it, or stop reporting such failures as retryable.

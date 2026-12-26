# Outbound contract validation that runs AFTER the side-effecting step makes `retryable: true` a lie

**Seen:** 2026-10-13, JengoWork task 4197 (an assistant gateway PR adding a v1 request/response contract).
**Level:** 2 (review pattern, no harness change).

## The pattern

A gateway adds a strict *response* contract (`ResponseValidator`) in front of a pipeline that already acts:
`agi.SendAsync` -> `ActionGate.ApplyAsync` (executes the mutation when Lango allows it, or creates an approval row) -> map -> validate.
When the validator rejects the answer it returns `502 upstream_invalid_response` with `retryable: true`, and the spec tells channel
authors "retryable problems are safe to retry with the same requestId". Both statements are false once the gate has acted:

- the gateway keeps no state per `requestId` (it is only copied into `gw.request_id` metadata), so a retry runs AGI and the gate again;
- the validation failure is detected only after the executor ran.

## Proof (throwaway test, deleted afterwards)

`AuthGatewayFactory`: Lango returns Allow, AGI answers one action `{Id:"", Tool:"update_task"}` (the `required` members of the AGI DTO accept an
empty string), POST to the message route. Result: `status=502 executed=1` and body `retryable:true, errors[0].field = actions[0].id`.
A client following the spec retries and the change runs twice. The flat route has no response validation and so had no such failure mode:
the hazard is introduced by the new outbound check, not by the pipeline.

## How to look for it in a review

1. When a diff adds validation of an *upstream answer*, find where it sits relative to the first side effect (executor call, DB write of an
   approval, outbound message). Validation after the effect can only report, never prevent.
2. Grep the spec / problem catalogue for `retryable` or "safe to retry" and ask what idempotency key actually backs it (`requestId` echoed
   in a header is not one).
3. Reproduce with a fake that violates the upstream contract in a way the upstream DTO still deserialises (`required` string = empty is enough).

## Fix directions

- Validate or normalise the upstream's proposed actions before the gate runs.
- Either store the outcome per (user, requestId) for a short window and replay it, or report problems that follow an executed or held action
  as `retryable: false`, and do not promise safe retry in the spec until one of these exists.

## Side notes from the same review

- An adopted WIP flipped `AssistantController.cs` from CRLF to LF: a 180-line diff for one word (`partial`). `git diff --ignore-space-at-eol --stat`
  shows the real size; restoring the file's EOL makes the PR diff honest and avoids conflicts with other open PRs.
- The two parallel PR dispatches (develop gained #6 and #9 while #4 sat in review) left `Program.cs` and `AGENT_PROGRESS.md` conflicting. For
  the progress file take develop's version and re-append the PR's own entry, then check the diff has zero `-` lines.
- `( cmd > log; echo EXIT=$? >> log ) &` inside a `run_in_background` Bash call returns at once; poll the log for the EXIT line instead of
  trusting the completion notification.

Related: [[review-idempotency-gate-tied-to-record-not-action-success-474]] (same family: guarantee keyed to the wrong event),
[[fail-open-empty-list-used-as-ground-truth-in-diff-gate-750]].

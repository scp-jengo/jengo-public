---
title: Event-driven task intake: add an ingress that drops tasks into the existing queue, and keep it fail-closed
type: pattern
tags: [automation, webhooks, autonomous-agents, ingress, safety]
---

# Push intake instead of polling, without touching the execution path

## Insight

An automation platform is not a scheduler. A scheduler answers "when does this run"; the value of an event handler is "when X happens anywhere, do Y across N systems", with run history and retries. Used only as a timer, it adds nothing over the OS scheduler plus a heartbeat monitor. In an autonomous agent loop that polls a task tracker each cycle, polling is also a source of redispatch and no-op loops.

## Pattern

Add an ingress that creates a task in the existing queue and leave the execution path alone:

```
inbound event (chat message / webhook / API call)
   -> intake API  POST /api/intake/task
   -> creates a task (status "todo") through the EXISTING tracker service
   -> the existing poller / refinement / execution loop runs it, unchanged
```

Because the ingress behaves like a human filing a task, the autonomous machinery does not change. Contract sketch: bearer or API-key auth with a constant-time compare, body `{ title, description, source, requestedBy, priority, dedupeKey }`, `201` on create, `200` on a dedupe hit, rate limited, every intake logged, the key never logged.

## Safety discipline (this ultimately runs code)

- Additive only: new endpoint and service, execution and polling untouched.
- Fail closed: if disabled or the API key is unset, the endpoint no-ops (503). It cannot run open.
- Default off: a source-side forwarder ships inert (disabled, empty sender allowlist), so merging changes nothing until an operator configures key, endpoint, allowlist and the enabled flag. That property lets a security-sensitive ingress merge safely.
- Sender allowlist on the source side.

## Where an automation platform fits

Worth it for multi-system event glue (payment received to record, receipt and notification; form to task, email and CRM row; PR merged to changelog and notice). Keep workflows exported as JSON in git. Not worth it for a single script on a timer.

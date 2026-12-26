---
name: jit-prod-access-headless-session-timeout-routes-to-needs-input-1646
description: JIT prod-access broker (request_prod_access.py) can leave a request pending past a headless session's feasible wait window - don't block, route to needs input with the request id
---

# JIT prod-access request outliving a headless session's wait window

`jengo-system-private/tools/prod-access/request_prod_access.py` requests temporary SSH
access to a production server and blocks, polling every 5s, until the owner approves/denies
on his phone (ntfy push + WhatsApp tap links) or its own `--timeout` (default 600s)
elapses. The SERVER-side request does not expire on the same schedule - `pending_timeout_minutes`
in the service's own config is independent and can be much longer, so a client that "gives up
waiting" after 600s leaves a request that is still genuinely `pending` and approvable later
(via the service's status endpoint for that request id).

**Confirmed on task 1646** (a TLS-certificate repair task, 2026-09-07): a live
IIS TLS-cert task explicitly gated its own SSH access on the owner's approval (no prior go-ahead
comment on the task). The vault holds a working request token plus `requests`/`ssh-keygen` are both available on this host, so the
broker is genuinely runnable end-to-end from an orchestration session, not just a documented
option. The request pinged the owner's phone and sat `pending` the entire 600s wait; a follow-up
status check afterward still showed `pending` (not denied, not timed out server-side).

**What this means for a headless/autonomous session:** do NOT loop/re-request or extend the wait
past the tool's own ~600s ceiling hoping for a late approval - that's exactly the kind of blocking
wait the orchestration harness warns against. Instead:
1. Make ONE request through the broker (proves you tried the real approval path, not just asked
   in a comment).
2. If it's still `pending` when your wait ceiling is hit, post ONE ClickUp comment stating the
   plan, that a JIT request is pending, and the request id - so a human (or a later dispatch that
   re-checks the same id) can complete the loop without a duplicate request.
3. Route via the existing PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE CHECK: `needs input` +
   `implementation_confidence=0` (nothing was implemented - the gate is upstream of any code/config
   change) - do not touch the live server without the approval landing.
4. A later dispatch on the same task should re-check the request's status before requesting
   a fresh one - the original may have been approved in the meantime (24h key TTL once approved).

See also `jengo-system-private/CLAUDE.md`'s "PRE-IMPLEMENTATION HUMAN GO-AHEAD GATE CHECK" (item g)
for the general pattern this instantiates: a task's own Technical notes naming a required human
approval blocks the START of work, not just the merge/review step.

**Update 2026-09-07, same task, later dispatch:** the two gates are separate and both can stall
independently. the owner posted a plain "go ahead" comment on the task (satisfying the item-g
go-ahead gate) roughly 13 hours after the plan was posted. A dispatch minutes later still had to
request a *fresh* JIT SSH request (the earlier one, requested before the go-ahead landed, had
expired past `pending_timeout_minutes` with no request id ever recorded in a comment) and it
timed out unanswered too, at the client's own wait ceiling, exactly like before. So "go-ahead
received" does NOT mean the JIT phone-approval step will resolve promptly, or at all, in the same
session - always record the request id in the routing comment (not just "requested access") so a
later dispatch can poll the SAME id via the status endpoint instead of stacking up a
new pending request (and a new ntfy/WhatsApp ping) every single re-dispatch.

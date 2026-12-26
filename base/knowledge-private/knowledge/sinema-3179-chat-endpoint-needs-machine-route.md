---
name: sinema-3179-chat-endpoint-needs-machine-route
description: a per-agent chat endpoint (claude --resume) is login-gated for the dashboard only — a server-side caller needs a separate machine-to-machine route, not a reuse of that URL
metadata:
  type: project
---

Task 3179 (Sinema: pause/resume an agent production session on a pending approval) needed to
fire jengo-agi's task-1013 `claude --resume <sessionId>` mechanism automatically from Sinema's
approval-decide API (approve/reject/edit a paid-generation request), not from a human clicking
chat in the jengo-agi dashboard. The obvious reuse target, the per-agent chat endpoint,
already wraps exactly the right call (`AgentCoordinator.SendChatMessageAsync`) — but it sits
behind the app's login gate (a middleware checking for an authenticated user), which only a logged-in dashboard session satisfies. A
server calling it gets a bare 401, no exception, no obvious diagnostic beyond "unauthorized".

**Why you can't just add it to the unprotected-paths allow-list:** that list is matched via
a plain prefix check with no route-pattern support.
The chat route has a dynamic segment BEFORE the literal suffix you'd want to
unprotect, so there is no prefix string that unprotects only that route without also unprotecting
every other dashboard endpoint sharing that prefix.

**The fix:** add a brand-new, dedicated route with NO dynamic segment before the literal path
(body: `{agentId, message}` instead of a route parameter) — protected by
the same inline shared-key check every other machine-to-machine endpoint already uses. This adds cleanly to the allow-list as an exact string with zero blast radius, and the
handler itself is a thin call-through to the same `coordinator.SendChatMessageAsync` the human
chat endpoint already calls — no new business logic, just a new front door.

## Implications for Jengo
Any future task that needs a Jengo-AGI-hosted agent's session resumed/chatted-with from OUTSIDE
the dashboard (task 3116, console/ask_user, was called out in 3179's own technical notes as
sharing this exact resume mechanism) should reuse this new dedicated resume endpoint rather
than re-discovering the login-gate problem or reusing the human chat route and hitting the same wall. More
generally: before assuming an existing HTTP endpoint on jengo-agi is reusable for a new
server-to-server caller, check whether it's in the allow-list (machine-callable) or relies on
user/cookie auth (dashboard-only) — the two are not interchangeable, and the fix for the
latter is a NEW standalone route, not a reuse of the human-facing URL, whenever the human-facing
route has a dynamic segment ahead of the part you'd want to unprotect.

## Secondary finding: HttpClient default timeout vs. a slow downstream call
`JengoAgiClient`'s shared `HttpClient` (Sinema-side) had no explicit `Timeout` override, so it
inherited the .NET default of 100 seconds. `SendChatMessageAsync` on the jengo-agi side legitimately
waits up to 3 minutes (`AgentCoordinator.ChatTurnTimeout`) for a real `claude --resume` CLI turn to
finish. A legitimately slow-but-successful resume would have been client-side aborted by Sinema's
own `HttpClient` before jengo-agi even finished responding, and reported as "jengo-agi unreachable"
— a false negative masquerading as a network failure. Fixed by setting `_http.Timeout` to 4 minutes
(comfortably above jengo-agi's own 3-minute cap) in the client constructor. General lesson: when
adding a client call to a synchronous long-running downstream operation, always check the calling
HttpClient's timeout against the callee's own worst-case duration — the default 100s is silent and
easy to miss until the exact call that legitimately takes longer than that starts failing.

## Connections
[[sinema-3109-stack-on-sibling-doc-invited-extension]] — same task series, base-branch stacking
convention this task also followed (PR #58 stacked on `task/3109-agent-session-runtime`, per the
registry's own note on shared `AgentSession` model changes).

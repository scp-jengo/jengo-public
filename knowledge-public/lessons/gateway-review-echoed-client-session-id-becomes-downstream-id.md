---
title: Gateway review: a client-supplied session id echoed back becomes the downstream session id
type: review pattern
tags: [review, gateway, multi-tenant, session, testing]
---

# Trace a rejected foreign id through every later use

A gateway correctly refuses to reuse a session id that belongs to another user or tenant (it creates a new session). But the proxy layer built its response session id as `request.SessionId ?? downstreamSessionId`, ignoring the id the downstream service actually returned. The controller then stored that response id as the downstream session id whenever it differed from the gateway's own, so the rejected foreign id was saved and forwarded downstream on later turns. A probe (throwaway test with a fake downstream emulating the proxy) showed one user's session row ending up with another user's session id.

Why tests missed it: the test fake replaced the whole proxy, so the mapping line never ran.

## Review rule

When a guarantee like "a foreign id is treated as unknown" exists, trace the rejected id through every later use (stored fields, outbound calls), and probe with a fake that mimics the real proxy's echo behavior, not the default fake. Fix: take the downstream-returned id as authoritative and never echo client input into stored or forwarded identifiers.

A related pattern: a tenantless token plus a tenant in the request body can split authorization from the downstream call.

# Gateway review: a client-supplied session id echoed back becomes the downstream session id

Pattern: a gateway correctly refuses to reuse a session id that belongs to another user/tenant (it creates a new session), but the proxy layer builds its response session id as `request.SessionId ?? downstreamSessionId` and ignores the id the downstream service actually returned. The controller then stores that response id as the downstream session id whenever it differs from the gateway's own id, so the rejected foreign id is saved and forwarded downstream on later turns. A probe (throwaway test, fake downstream emulating the proxy) showed one user's session row ending up with another user's session id.

Why tests missed it: the test fake replaced the whole proxy, so the mapping line never ran.

Review rule: when a "foreign id is treated as unknown" guarantee exists, trace the rejected id through every later use (stored fields, outbound calls), and probe with a fake that mimics the real proxy's echo behaviour, not the default fake. The fix is to take the downstream-returned id as authoritative and never echo client input into stored or forwarded identifiers.

Related: a sibling review where a tenantless token plus a tenant in the request body split authorization from the downstream call.

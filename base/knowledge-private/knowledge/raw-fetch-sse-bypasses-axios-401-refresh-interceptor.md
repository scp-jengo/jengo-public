# Raw `fetch()`-based SSE calls bypass axios's 401-refresh interceptor

Found reviewing a client-platform task 869eg5kc7 (PR #888), 2026-08-10.

## The pattern

A frontend that centralizes short-lived-access-token recovery in an axios response
interceptor (`api.js`: on 401, silently call a shared `refreshAccessToken()`, retry the
original request once, only force a logout if the refresh itself fails) protects **every
request that goes through that axios instance** — and only those. Any code path that needs
a genuinely *streamed* response body (Server-Sent Events, chunked transfer) cannot use axios
for that call (axios buffers the whole response) and reaches for a raw `fetch()` instead.
That `fetch()` call sits completely outside the interceptor's reach: a 401 on it is just a
response object with `status === 401`, with no shared recovery path applied to it at all.

In `a client-platform`'s case, this made a *routine, expected* event — the ~15-minute access
token used by every endpoint expiring mid-session (task 869ecnnya) — look like a hard backend
outage specifically for the SSE chat endpoints (the streaming chat endpoints), while
every other endpoint in the same app recovered invisibly. The frontend's own fallback-on-error
logic then papered over the real cause: `Chat.jsx` caught the streaming failure and fell back to
a non-streaming endpoint, which — for non-Admin/Proposer roles — also failed (role gate), and an
old always-succeeds client-side stub (`simulateTurn`, predating the real backend endpoints)
swallowed *that* failure too, returning a canned "the agent backend isn't reachable" reply. Three
independent masking layers stacked on top of one unhandled 401.

## Why this is easy to miss in review

- The interceptor code (`api.js`) looks completely correct and well-tested in isolation — it is.
  The gap isn't a bug in the interceptor; it's the assumption that "every request goes through
  it," which stops being true the moment streaming enters the picture.
- Server logs are the only thing that reveals the real mechanism quickly: a browser request
  401'ing in single-digit milliseconds (never reaching the controller) is the tell that this is
  an auth-layer short-circuit, not an application-logic failure — guessing from client-side
  symptoms alone (a generic error message) sends you looking in the wrong layer entirely.
- A stub/fallback reply that "always succeeds" is exactly the kind of code that makes this
  invisible to manual QA for a long time — every failure mode, expired-token or genuinely down,
  produces the identical user-visible message, so there's no symptom differentiation prompting
  someone to check server logs sooner.

## The fix

Give the raw-`fetch()` call sites their own minimal 401-retry wrapper that shares the *same*
in-flight-refresh guard the axios interceptor already uses (export it from `api.js` rather than
reimplementing), so a chat request and an unrelated axios call expiring at the same moment
trigger one refresh, not a race:

```js
async function fetchWithRefresh(doFetch) {
  let res = await doFetch();
  if (res.status === 401) {
    try { await refreshAccessToken(); }
    catch { return res; } // refresh itself failed — surface the original 401, no infinite retry
    res = await doFetch();
  }
  return res;
}
```

Two details matter: (1) any per-request header that rotates alongside the token/session (here,
a CSRF double-submit cookie, re-issued by the same refresh call) must be **read fresh inside the
retry closure**, not hoisted above `fetchWithRefresh` — a retry that reuses the pre-refresh
header value fails identically to not refreshing at all; (2) once the *always-succeeds* stub
fallback is removed, every catch block up the call chain needs to actually propagate/display the
real error instead of assuming success — removing a masking stub without auditing its callers
just moves the silent-failure problem one level up.

## Reusable checklist

Whenever a frontend mixes an axios instance with centralized 401-refresh-and-retry *and* one or
more raw `fetch()`/`XMLHttpRequest` call sites (streaming responses, file downloads, WebSocket
upgrade handshakes, anything that can't go through the shared HTTP client), grep for every such
raw call site and ask: does it have its own 401 recovery, or does an expired token there look
like a dead backend? If there's a fallback-on-error UI path behind it, check whether that
fallback's *own* failure mode is visible to the user or silently swallowed — a masking stub
anywhere in the chain hides the real signal from both users and future debugging sessions.

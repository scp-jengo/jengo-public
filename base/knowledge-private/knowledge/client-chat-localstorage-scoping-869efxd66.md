---
title: Chat history leaks between users via unscoped localStorage key
task: 869efxd66
date: 2026-08-09
---

# Pattern: client-persisted state not namespaced by user + not cleared on logout = cross-user leak on shared browser

## Finding

An AI-agent chat service in a client web app persisted the conversation list (and a sibling execution list) under
fixed global `localStorage` keys that were not namespaced by the authenticated user's id, and the
logout handler revoked the session server-side but never cleared those keys. On any shared
browser/workstation, the next user to log in inherited the previous user's full chat history in
the UI: a real privacy leak, not just a cosmetic bug.

The file's own header comment said persistence was client-side "for now" pending a real backend
chat-history endpoint, so this was known-temporary scaffolding that never got the one line of
user-scoping it needed.

## Why this matters beyond this one ticket

The app had already done a real cookie-based session-auth migration that hardened server-side
session handling. That migration did NOT audit client-side `localStorage`/`sessionStorage` writes
for the same per-user-isolation property: cookie auth being correct says nothing about whether
client-persisted UI state is scoped to the session it was created under.

**General rule (for any SPA with a shared-workstation use case):** any
`localStorage`/`sessionStorage` key written by a "not backend-persisted yet" feature is a
candidate for this bug class. Before accepting "we cache X in localStorage for now" as low-risk,
check two things:
1. Is the key namespaced by user id (or cleared on logout)?
2. Does the logout handler (or equivalent) clear ALL such keys, not just the auth token?

## Reuse

When reviewing or refining any ticket that touches client-side caching, draft
state, or "temporary localStorage persistence until the real endpoint exists," grep the frontend
source for `localStorage.setItem`/`getItem` and check each hit against the two questions above.
Do not assume this is an isolated one-off.

See also: [[review-cors-credentials-config-doesnt-prove-cross-origin-869ecnnyb]] (same cookie
migration, different gap: CORS credentials config vs. localStorage scoping; both are
examples of "the auth migration didn't reach every consumer of session state").

## Outcome (2026-08-09)

Fixed as diagnosed: a small user-scope helper (set the active user id on login/getMe/logout, and
wrap storage keys in a scoped-key function). Running the "Reuse" grep during implementation
immediately surfaced a THIRD unscoped key beyond the two the ticket named (the prompt-templates
store, reachable from the same chat composer, same bug class). It was fixed in the same PR rather
than filed as a follow-up, since it was the identical one-line pattern in the same feature area.
This confirms the general rule is worth running proactively: the codebase had 3 instances of the
same bug class in the same feature, not 2. See also
[[a client-platform-frontend-build-auto-bumps-version-js]] (an unrelated repo-specific gotcha hit
while verifying this fix: every `npm run build` dirties a tracked file).

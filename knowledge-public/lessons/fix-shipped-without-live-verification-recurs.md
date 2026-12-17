---
title: A redirect fix whose own notes admit 'never verified live' is not closed: it recurred as a fresh bug report
type: pattern
---

# A redirect fix whose own notes admit 'never verified live' is not closed: it recurred as a fresh bug report

Two prior fixes for a post-login redirect bug behind a reverse proxy were merged and code-reviewed, and both carried an explicit written caveat that they had not been confirmed with a real browser login round trip (no test credentials were available). About two and a half weeks later a user filed the same symptom the fixes were supposed to eliminate.

The caveat was a prediction, not boilerplate. Rules:
- A merged, reviewed bug fix with a documented verification gap is provisionally fixed, not closed. Keep the task open, or create a verification follow-up, until a real end-to-end round trip has been performed.
- When a fresh report describes the same symptom, first check which earlier fixes carried an unverified caveat before assuming a new root cause, and reproduce on the live path (proxy, TLS termination, forwarded headers) rather than only in unit tests.
- Redirect and auth fixes behind reverse proxies are especially prone to this because the failing behaviour depends on the deployment topology that unit tests do not model.
- If credentials for a real login are the blocker, provision a test identity as part of the fix, not afterwards.

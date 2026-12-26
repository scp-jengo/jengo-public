---
title: Jengo Meet Alexa skill (5123) - self-hosted request verification, allow-list, meetings key, and why an Echo cannot be the microphone
source: task 5123 (JengoWork board 6), PR <github-org>/jengo-live-meeting#108, 2026-10-10
type: pattern
date_integrated: 2026-10-10
tags: [jengo-live-meeting, alexa, request-signature, api-key-scope, openssl-test-cert, consent]
relevance_to_jengo: any future voice front end (Hub 5129, Gateway) reuses the pattern: remote control + narrow key + allow-list, audio only via the consented browser path.
---

# What was built

`alexa/` (ask-sdk-core) mounted at `/api/alexa` by server.js only when ALEXA_SKILL_ID, ALEXA_ALLOWED_USER_IDS and ALEXA_MEET_API_KEY are all set. Three intents, four REST calls, one `jm_` key with the meetings scope. Read-only `GET /api/meetings/:id/status` added (and to lib/api-keys.js READABLE).

# Patterns worth reusing

- **Verify Amazon's signature yourself, with injectable certificate fetch and trust roots.** Rules: cert URL https + s3.amazonaws.com + /echo.api/ + no port/userinfo (check BEFORE downloading), SAN echo-api.amazon.com, validity window, chain to a root (Node: crypto.X509Certificate checkIssued + verify, roots = tls.rootCertificates), Signature-256 (or legacy SHA-1) over the raw bytes (express.raw, never a re-serialised parse), 150 s timestamp. All failures = one plain 400.
- **Test it without Amazon:** make a self-signed cert with openssl at test time (a config file with subjectAltName, `-days 1`), inject it as the chain and the only root; expiry is tested by moving `now` forward. No key material is committed (secret scanners flag PEM keys). Skips are not needed: Git for Windows and CI both have openssl.
- **Fail closed on enablement:** no allow-list means anybody; so the router is not mounted unless id, allow-list and key are all set. A refused Alexa user id is logged once so the administrator learns which id to add.
- **Mount order:** the route must come BEFORE express.json() and the auth gate (raw body for the signature; Amazon has no session).
- **Manifest test:** a new top-level directory (alexa/) needs both deploy_update.py entries and a walk() line in test/deploy-manifest.test.js; the test only scanned lib/ and public/.
- Bash tool halves backslashes inside quoted heredocs: put regex-heavy Python in a file (Write tool).

# Why an Echo cannot be the microphone (expected; spike still HUMAN)

A custom skill gets Alexa's recognised intent (and slot values) as signed JSON, never audio, and only while a skill session is open after the wake word. Sources: Amazon custom-skills page and "Host a custom skill as a web service" (URLs in docs/alexa.md). Consent therefore stays in the browser; Alexa only speaks the notice.

Related: jengo-live-meeting-5129-hub-usb-mic-... (Hub as device source), jengo-live-meeting-alexa-5123-refined-... memory, jengo-live-meeting-api-key-auth-live-no-key-minted-4000.

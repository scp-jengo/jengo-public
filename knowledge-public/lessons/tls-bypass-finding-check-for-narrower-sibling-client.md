---
title: A "TLS validation disabled" finding may duplicate a narrower, correct pattern already in the same file
type: pattern
tags: [security, tls, httpclient, aspnetcore, refinement]
---

# TLS-bypass findings: look for a narrower sibling pattern before designing a new gate

## Case

A startup file registered a named HTTP client whose callback accepted any server certificate, unconditionally, with no config gate. One integration used it, against real external URLs, with credentials sent over it. The same file already had the correct, narrower pattern for the actual need (a local test site without working TLS): a second named client gated on a config flag that, when off, only allows plain HTTP URLs and never touches certificate validation.

The insecure client was a lazy over-solve of a problem already solved elsewhere. The fix: point the integration at the existing correct client and delete the insecure one. No new mechanism needed.

## Rules

- On any "accepts any certificate" finding, search the same startup/DI file for other client registrations for the same service before proposing a new flag.
- Keep two things apart: allowing plain HTTP to a trusted local host (no encryption, low risk) versus disabling certificate validation (any active attacker can present any certificate undetected).

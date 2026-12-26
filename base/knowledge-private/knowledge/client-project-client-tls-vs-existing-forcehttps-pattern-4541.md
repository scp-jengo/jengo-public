---
title: A named HTTP client that disables TLS validation can be a lazy over-solve of a narrower need already solved correctly elsewhere in the same file
source: Security-scan refinement batch (client project)
type: discovery
date_integrated: 2026-09-29
tags: [security, tls, httpclient, aspnetcore]
relevance_to_jengo: Reusable check for any "disables certificate validation" finding: look for a narrower sibling client registration in the same startup file before writing the fix.
---

# TLS-bypass findings: check for a narrower sibling pattern before proposing a new gate

## Core Claims

1. A startup file registered a named HTTP client with a callback that accepts any server certificate, unconditionally and with no config gate. It was used by exactly one integration, against every project's real configured external URL, and credentials were sent over it with zero certificate verification.
2. The same file already contained the correct, narrower pattern for the actual underlying need (supporting a local dev/test site without working TLS): a second named client gated on a config flag (default: HTTPS enforced) which, when off, only allows plain HTTP URLs and never touches certificate validation. Other services already used it.
3. The insecure client was a duplicate over-solve: the same "local test site has no valid TLS" problem, solved by a blunt, unconditional mechanism (disable all certificate checking, forever, for every project) instead of the existing config-gated HTTP-allow pattern.
4. The refined fix: point the one integration at the existing correct client and delete the insecure one. No new mechanism needed.

## Key Concepts

- When a scan reports an unconditional TLS or certificate bypass, search the SAME startup file for other named client registrations for the same external service before proposing a new flag or allow-list. More than one registration is a strong signal that an earlier, narrower, correct pattern exists.
- Keep two things separate: allowing plain HTTP (no encryption, but no active interception risk if the network path is trusted, such as localhost) versus disabling certificate validation (an active attacker can present any certificate undetected). The first is a legitimate low-risk dev convenience; the second is a real interception vector regardless of intent.
- This is another remediation shape within the same batch: fully agent-doable, single-file, resolved by pointing at an already-correct sibling pattern.

## Actionable Takeaways

- On any "TLS validation disabled" or "accepts any certificate" finding: look in the same file (and shared startup or DI config) for other clients serving the same service before designing a fix.
- Treat "allow HTTP for a known-safe local host" and "disable certificate validation entirely" as conceptually distinct when reading or writing this class of fix.

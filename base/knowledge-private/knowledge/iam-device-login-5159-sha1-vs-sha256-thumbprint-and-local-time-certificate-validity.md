---
title: IAM device login 5159 - two latent bugs found while hardening (SHA-1 vs SHA-256 thumbprint, local-time certificate validity) and the one-time-nonce design
source: task 5159 (JengoWork board 44, IAM System), 2026-10-12, PR #202
type: pattern
date_integrated: 2026-10-12
tags: [iam, device-auth, x509, thumbprint, utc, nonce, lockout, jengowork]
relevance_to_jengo: any code that stores or compares X509Certificate2 values; any in-memory replay/lockout guard; device-login follow-ups 5242 and 5243 build on this.
---

# What 5159 turned up besides the asked-for hardening

1. **`X509Certificate2.Thumbprint` is SHA-1 (40 hex).** `CertificateAuthorityService` stored it in `DeviceCertificate.Thumbprint`
   (documented as SHA-256) while `DeviceAuthenticationService` compared `GetCertHashString(SHA256)`. A CA-issued certificate could
   therefore never log in by certificate. Fix: one helper (`CertificateThumbprint.Sha256`) for issue, validate and login, plus an
   idempotent start-up backfill that recomputes from the stored PEM (IAM uses `EnsureCreated`, never `Migrate()`, so a migration
   holding an UPDATE would not run - same reasoning as the 5224 API key backfill). Grep for `.Thumbprint` whenever an entity says SHA-256.
2. **`X509Certificate2.NotBefore/NotAfter` are LOCAL times.** The login compared them with `DateTime.UtcNow`; on a host east of UTC
   a fresh certificate is "not yet valid" for the offset. This dev server is UTC+1, so every trusted-gateway test failed until
   `.ToUniversalTime()` was added. Compare as UTC, and test with a certificate whose NotBefore is 5 minutes ago.

# Design that held up

- Replay guard: atomic check-and-set under one lock over `IMemoryCache`; store the expiry as the value and decide with the injected
  `TimeProvider` (the cache's own expiry only frees memory), so tests can step the clock. Nonce lifetime = 2 x timestamp window + slack,
  because a timestamp is accepted from T-5 to T+5 minutes. Spend the nonce only AFTER the secret verified, else an outsider burns nonces.
- Lockout: key on the device id, track only ids that exist (invented ids cannot grow state), never extend an active lock, clear on success.
- One generic failure plus equal timing: run every cheap check first, then exactly one BCrypt verify (dummy hash when an earlier check
  failed). Untrusted callers must not count toward a device lock, or anyone could lock cert devices with public PEMs.
- Mutation check that paid off: temporarily disabling the gateway check, nonce store and lockout made 14 of 26 new tests fail.

# Process note (7th TODO session to hit it)

The dispatch prompt still lacks the busy-first hop: `todo -> review` is HTTP 403, then `busy`, a comment posted AFTER busy, then
`review` + score lands. See [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]. Also: Python text-mode
`open(p,'w')` on Windows wrote CRLF into LF-in-git files and made diffs whole-file; open with `newline=''` or write bytes.

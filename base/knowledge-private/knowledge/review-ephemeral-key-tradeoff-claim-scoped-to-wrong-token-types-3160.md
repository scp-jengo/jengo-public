---
title: PR's own "acceptable tradeoff" claim for an ephemeral/rotating crypto key misidentified which token types it actually affects — verify against library source, not the PR's prose
source: task 3160 (iam-system, PR #110), 2026-09-11
type: pattern
date_integrated: 2026-09-11
tags: [review, openiddict, encryption, refresh-token, session-invalidation, verification]
relevance_to_jengo: adds a review check for any PR that swaps a persistent crypto credential for an ephemeral/in-memory one and states which artifacts become invalid as a result
---

# Ephemeral-key tradeoff claim scoped to the wrong token types

## Core Claims

1. PR #110 fixed a real production outage: OpenIddict's `AddEncryptionCertificate(cert)` throws
   `InvalidOperationException: The specified certificate is not a key encryption certificate.`
   when the cert only has `DigitalSignature` key usage (true of `signing.pfx` in this repo, since
   it's shared with `AddSigningCertificate`). The fix, `.AddEphemeralEncryptionKey()`, is
   objectively correct and necessary — the alternative was a service that could not start at all.
2. The PR's own description scoped the tradeoff as "encrypted tokens (access/ID tokens) become
   invalid after a restart ... acceptable since access tokens are 15-minute lived." Both halves of
   that sentence are wrong when checked against OpenIddict's actual source
   (`OpenIddictServerHandlers.Protection.cs`, `AttachSecurityCredentials` handler):
   ```csharp
   context.EncryptionCredentials = context.TokenType switch
   {
       TokenTypeIdentifiers.AccessToken when context.Options.DisableAccessTokenEncryption => null,
       TokenTypeIdentifiers.IdentityToken                                                 => null,
       _ => context.Options.EncryptionCredentials[0]
   };
   ```
   - Identity tokens are **never** encrypted (signed only) — the PR's mention of "ID tokens" is
     simply incorrect, they're unaffected by the encryption key either way.
   - Every other token type — access tokens, **refresh tokens**, authorization codes, device/user
     codes — falls into the `_` branch and uses the single shared `EncryptionCredentials[0]`. The
     PR never mentions refresh tokens at all, despite this app configuring
     `SetRefreshTokenLifetime(TimeSpan.FromDays(7))`.
3. With `AddEphemeralEncryptionKey()`, the key is a fresh in-memory RSA pair generated on every
   process start. Every refresh token issued before a restart becomes permanently undecryptable
   the instant the process restarts — not after 7 days, on the *next* restart, whatever that
   timing happens to be (deploy, crash, IIS app-pool recycle, which happens periodically by
   default, not just on deploys). The practical effect is a hard full re-login for any user who
   isn't mid-session at that exact moment, not the "background token refresh" the PR's own
   "clients re-authenticate on 401" framing implies.
4. This was verified two ways, not just by reading source: (a) fetching the actual handler file
   from `openiddict/openiddict-core` on GitHub and reading the switch statement directly; (b) a
   ~30-line standalone console repro (`ServiceCollection().AddOpenIddict().AddServer(...)`) that
   generated a real DigitalSignature-only cert with openssl and proved both directions live — the
   old code throws the exact reported exception, the new code doesn't. Static reasoning about
   "which tokens does an encryption cert protect" is exactly the kind of claim that's easy to get
   subtly wrong from memory (I did, on the first pass, before checking the source) — a few minutes
   of empirical verification settled it definitively instead of leaving it as a guess.

## Implications for Jengo

- This is not a reason to block the merge — the fix is strictly better than the outage it
  replaces, and the tradeoff really is acceptable, just not for the reason or scope the PR states.
  Handled per the existing DOD-ASSERTS-PRE-EXISTING-PROTECTION / ORTHOGONAL-DEFERRED-DECISION
  pattern: merge on the PR's real, correct scope, and name the corrected impact + a follow-up task
  in the consolidating comment rather than bouncing to todo.
- Generalizes into a new review check: whenever a diff swaps a **persistent** crypto
  credential (a cert, a key loaded from config/KMS) for an **ephemeral/in-memory/rotating** one,
  and the diff's own description or comments states which artifact types become invalid as a
  result, don't inherit that scoping — grep the actual library source (or decompile/read the
  installed package if closed-source) for every consumer of that credential type. A credential
  used for "encryption" in one library can protect several structurally different token/artifact
  types under one shared option, and the set the author remembers is frequently incomplete or
  wrong, especially for short-lived vs. long-lived artifacts sharing the same key.
- The library-source-reading technique here (fetch the specific handler file straight from the
  dependency's public GitHub repo via `api.github.com/repos/.../contents/...`) is fast and cheap
  when the exact behavior isn't confidently known from training data — cheaper than guessing and
  much cheaper than a wrong finding (or a missed one) in a security-tagged task.

## Connections to Existing Knowledge

- Same proportionality logic as `DOD-ASSERTS-PRE-EXISTING-PROTECTION` and
  `ORTHOGONAL-DEFERRED-DECISION` in the review protocol — a real, verified inaccuracy that doesn't
  block a merge which is objectively an improvement, but is worth a named, evidence-backed
  follow-up rather than silence.
- Extends `review-merge-via-git-ssh-when-github-api-dead-739` (used in this same session to
  actually land the merge — `owner` gh CLI/API tokens are still dead on this host,
  confirmed again 2026-09-11) with another live confirmation the SSH+git-merge path works and
  GitHub's own backend auto-detects the merge and marks the PR "Merged" with zero API access.

## Actionable Takeaways

- Filed JengoWork task 3314 (board 44, IAM system) as the concrete follow-up: provision a
  dedicated RSA cert with `KeyEncipherment` usage for encryption, reprioritized as near-term
  rather than someday, given the corrected scope of impact.
- Add this as a new numbered check in the review protocol's crypto-credential-swap family
  (sits next to the CAPABILITY-REMOVAL SAFETY-CLAIM and FAIL-OPEN-DEFAULT checks in spirit): a
  PR's own stated scope of "what breaks" for an ephemeral-credential swap is a claim to verify
  against the actual dependency's source, not a fact to inherit.

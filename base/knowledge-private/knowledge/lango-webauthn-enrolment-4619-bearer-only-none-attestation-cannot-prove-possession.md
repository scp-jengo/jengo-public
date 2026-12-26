---
title: Lango WebAuthn enrolment (task 4619) - bearer-only enrolment, why step-up is the real control, and an unimplementable "mark finding resolved" criterion
source: JengoWork task 4619 (Lango, board 64), security-scan intake
type: project
date_integrated: 2026-09-30
tags: [lango, webauthn, fido2, security-scan, refinement, step-up]
relevance_to_jengo: reusable design for any "enrolment of a second factor needs a real ceremony" ticket, and a trap in scan-intake acceptance criteria
---

# Lango WebAuthn enrolment: what the refinement found

## What the refinement found in the design
- Second-factor enrolment checked only that the caller was a human with a bearer token, then stored any client-made credential id and public key that merely parsed; the request had no challenge field at all, so there was no proof of possession and no replay protection.
- The credential-id index was globally unique while lookups filtered by tenant, so a cross-tenant collision surfaced as a database error (500) rather than a clean rejection, and there was no per-identity cap.
- No client called the enrolment route yet, so the contract could change without a client migration.
- Assertion verification during step-up happened only when the workflow listed the passkey method; other step-up methods were satisfied by the challenge id alone (separate gap, not part of this ticket).

## Design decisions taken in the refined spec
- **Step-up for enrolment is two-tier.** An identity with an enrolled passkey must present an assertion from one of them
  (the same single-use server challenge can carry it). The first passkey has nothing to assert with, so it needs a fresh
  interactive login: `auth_time` within a configurable window (default 5 min), failing closed when the token has none.
  Residual risk, stated plainly: a freshly stolen token can still enrol the first passkey.
- **Attestation `none` cannot prove private-key possession.** Registration has no signature at all in that format; only
  signed formats (packed self/basic, tpm, ...) do. Synced passkeys send `none`, so rejecting it would lock them out. The
  spec therefore allows `none` by default and treats step-up as the real control, with an optional `RequireSignedAttestation`.
  Do not promise "proof of possession" in a ticket without saying which attestation formats deliver it.
- Fido2 4.0.1 has the registration API needed: `IFido2.RequestNewCredential(RequestNewCredentialParams)`,
  `MakeNewCredentialAsync(MakeNewCredentialParams)` with `IsCredentialIdUniqueToUserCallback` (make it check globally).

## Trap: a scan-intake acceptance criterion that cannot be delivered
The pre-seeded description demanded "finding is marked resolved in `.jengo/security-findings.json`". In Lango that file is
untracked (`?? .jengo/`), the scanner prompt says to append only ("NEVER edit, remove, reorder"), and the record schema has no
status field . A PR cannot satisfy it. Replace it with
"PR cites the finding id". Check the findings file's tracked-ness and schema before keeping any criterion that edits it.
Other Lango scan siblings (4628, 4630) carry no such criterion, so this was a pre-authoring error, not a template bug in
`SecurityScanService` (its intake text only says re-scanning will not open a duplicate).
UPDATE 2026-09-30: NOT a one-off - task 4625 carried the identical criterion. See
`lango-redeploy-runbook-vault-key-file-4625-securestring-coercion-stale-vault-coordinates-ledger-ac-recurs.md`.

## Reuse
- Testing this later: `WebAuthnTestAuthenticator` (from task 3142) needs a registration builder (attestationObject with
  fmt `none`, authData carrying attested credential data; `Fido2` brings `System.Formats.Cbor` transitively).
- Related: [[lango-3142-mechanical-gate-7th-occurrence-plus-webauthn-test-authenticator]],
  [[lango-decide-endpoint-tenant-source-4630]], [[a client project-authorize-convention-plus-security-scan-batch-4544]].

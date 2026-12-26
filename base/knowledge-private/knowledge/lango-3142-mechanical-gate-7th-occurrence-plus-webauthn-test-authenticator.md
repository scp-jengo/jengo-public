---
name: lango-3142-mechanical-gate-7th-occurrence-plus-webauthn-test-authenticator
description: Task 3142 (Lango WebAuthn step-up verification) produced a 7th occurrence of the base-repo-edit mechanical gate miss, with a new trigger shape (a long external-reference research phase before the first Edit/Write masked the transition), plus a reusable pattern for testing FIDO2/WebAuthn assertion verification headlessly with a real in-process software authenticator
metadata:
  type: project
---

## Part 1: mechanical gate, 7th confirmed occurrence, new trigger shape

The orchestration prompt already names six prior base-repo-edit violations (869egbcc1, JengoWork
task 211, 869ej11zv, 869ehd33b, task 798, task 1650) and explicitly warns that the violation always
happens at the first Edit/Write call, not during investigation. Task 3142 is a 7th, on Lango, with a
genuinely new trigger shape worth naming separately from the five already documented there.

**What happened:** this was a from-scratch security feature (real WebAuthn/FIDO2 assertion
verification), not a small fix. Before writing any code, a long, legitimate investigation phase ran
in the BASE repo (`C:/projects/lango`, no `-<taskId>` suffix): reading the existing decide-flow
source files, then fetching Fido2NetLib's own source from GitHub (`raw.githubusercontent.com`) into
scratch files under `C:/temp/fido2ref_3142/` to determine the library's exact API surface (there is
no offline docs cache for a NuGet package's C# API — reading the real source was the only reliable
way to get exact constructor/method signatures right). That phase alone ran roughly 15 Read/Bash
tool calls. By the time entity/config/endpoint code was ready to write, ~10 files had already been
read from the base repo and ~10 more fetched from GitHub — the base repo had become the working
context for a long time, and the first `Edit`/`Write` call landed there by simple continuation of
"where I've been working," with zero conscious decision to target it. The existing gate text's own
framing ("this feels like a continuation of investigation, not a new phase requiring new setup") was
already true here, but a NEW variant of it: the investigation itself spanned two different kinds of
material (this repo's own source, plus an external library's source), and juggling both made the
"now I am done investigating, now I write code" boundary even less salient than a single-repo
investigation would have been.

**How it was caught:** not by the gate firing proactively — by a `git status --short` run only
because the session was already at the point of allocating a worktree per the mission checklist's
step 2, well AFTER ~800 lines of production code and tests had already been written and a full test
suite pass had already run clean, all in the base repo. Recovery used the safe path the gate's own
fallback already describes: `git stash push -u` (stash working tree + untracked files) in the base
repo, `git worktree add -b <branch> <path> origin/develop`, `git stash apply` in the new worktree,
`git stash drop` once confirmed, re-verify `git status --short` clean in the base repo. No git
history was ever created in the base repo (only working-tree changes), so this recovered cleanly
with zero data loss and zero wasted diagnosis — the point the existing gate text promises.

**What might actually close this, since six prior textual reinforcements haven't:** the gate as
written is a reminder to self-check before the first Edit/Write. What was missing here was a
STRUCTURAL trigger tied to the moment research material starts accumulating in scratch space, not
just to the Edit/Write call itself — e.g., the first time a session runs `mkdir C:/temp/<slug>_<taskId>`
or otherwise creates a working scratch directory for external reference material, that is itself a
signal the task has moved from "quick lookup" to "build something," which is exactly the class of
task where the gate matters most. A future prompt revision could tie the gate check to "first scratch
directory created" as an ADDITIONAL trigger point, not just "first Edit/Write call" — catching it
one step earlier, before any production code exists to have to move. Not implemented in this session
(would require an AgentCoordinator.cs prompt change, out of scope for this task), but worth
proposing if this recurs an 8th time on a similarly research-heavy task.

## Part 2: verifying WebAuthn/FIDO2 assertion checks headlessly, with a real software authenticator

A reusable pattern for any future task needing to prove server-side WebAuthn assertion verification
actually rejects bad signatures rather than being configured permissively (Fido2NetLib, the
maintained .NET FIDO2 library — package id `Fido2`, namespace `Fido2NetLib`):

- **Registration-side COSE encoding, without a browser:** `Fido2NetLib.Objects.CredentialPublicKey`
  has a public constructor `CredentialPublicKey(ECDsa ecdsaPublicKey, COSE.Algorithm alg)` that
  builds a spec-correct COSE_Key CBOR map directly from a .NET `ECDsa` public key — `GetBytes()`
  returns exactly the bytes a real browser's `attestationObject.authData.attestedCredentialData
  .credentialPublicKey` would contain. No hand-rolled CBOR needed on either the production or the
  test side.
- **Assertion signing format:** the WebAuthn wire format signs with ASN.1 DER-encoded ECDSA
  (`CryptoUtils.SigFromEcDsaSig` inside Fido2NetLib converts DER → IEEE P-1363 before calling
  `ECDsa.VerifyData`). A .NET test authenticator must sign with
  `ecdsa.SignData(data, HashAlgorithmName.SHA256, DSASignatureFormat.Rfc3279DerSequence)` — signing
  in the default P-1363 format instead makes every assertion fail signature verification, proving
  nothing about the real check under test (this is the number-one way a "verification" test can
  pass for the wrong reason: silently testing that the check rejects garbage, not that it accepts
  something genuinely valid).
- **`AssertionOptions` should be hand-built, not generated via `IFido2.GetAssertionOptions(...)`,**
  whenever the real challenge already exists server-side (e.g. an existing single-use challenge
  store). `GetAssertionOptions` mints its OWN fresh random challenge — calling it would verify a
  signature over the wrong bytes entirely. Construct `new AssertionOptions { Challenge = <the real
  challenge bytes>, RpId = ..., AllowCredentials = ..., UserVerification = ... }` directly instead.
- **`Fido2VerificationException.Code` (`Fido2ErrorCode`) is the built-in distinct-rejection-reason
  mechanism** — `InvalidSignCount` for a counter regression (the clone-detection signal),
  `InvalidRpidHash`, `UserPresentFlagNotSet`, `UserVerificationRequirementNotMet`,
  `InvalidAuthenticatorResponseChallenge` for a replayed/mismatched challenge, etc. Mapping this enum
  to an application-level failure enum gives "malformed / replayed / wrongly-signed / cloned
  authenticator each get a distinct rejection reason" for free, without writing any of that
  discrimination logic by hand.
- **Authenticator data for a plain assertion (not a registration) is exactly 37 bytes**: 32-byte
  SHA-256 RP-id hash + 1 flags byte (`UP=0x01`, `UV=0x04`, others per the WebAuthn spec's
  `AuthenticatorFlags` enum, already public in `Fido2NetLib.Objects`) + 4-byte big-endian signature
  counter. No attested credential data, no extensions — those only appear during registration.

This whole pattern (COSE key gen, DER signing, hand-built AssertionOptions, authenticatorData
construction, error-code mapping) produced 13 passing tests against real cryptography — no mocked
signature check anywhere — for a Fido2NetLib integration with zero prior local precedent in this
codebase. Reusable verbatim for any future FIDO2/WebAuthn task, in Lango or elsewhere.

## Key relation

Sibling of the six prior mechanical-gate occurrences already named in the orchestration prompt
(869egbcc1, JengoWork task 211, 869ej11zv, 869ehd33b, task 798, task 1650) — same failure class, new
trigger shape (external-library-research phase, not just same-repo investigation). Also the first
Lango board-64 knowledge note that is NOT about refinement-quality (stale premise, ADR drift, wrong
code path) — [[lango-board64-preauthored-adr-descriptions-exceed-charcap]] and its siblings all cover
refinement traps; this one covers a from-scratch implementation task instead.

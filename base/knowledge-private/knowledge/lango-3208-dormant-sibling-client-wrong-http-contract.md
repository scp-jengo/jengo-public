---
name: lango-3208-dormant-sibling-client-wrong-http-contract
description: Lango board-64 refinement found a THIRD flavor of "codebase has a look-alike implementation" trap - a dormant, never-wired sibling client that genuinely calls the real target system but with a wrong/unverified HTTP contract, making it a dangerous reference for a new implementation
metadata:
  type: project
---

Task 3208 ("Implement ISecretResolver so vault-coordinate secrets can actually be resolved",
Lango board 64) extends the pattern in [[refinement-ticket-technical-notes-can-cite-wrong-code-path-3142]]
with a variant that doc doesn't cover.

**3142's lesson:** a ticket's own Technical notes can point at a real, existing, compiling file
that is nonetheless dead code with respect to the live request path (two parallel
implementations, only one wired in).

**3208's addition:** even when a ticket's premise is fully accurate (verified: `ISecretResolver`
really is unimplemented/unregistered/uncalled, `SecretRef`/`SecretLiteralGuard` really do work as
described), the codebase can still contain a THIRD kind of trap the ticket itself never
mentions - a dormant sibling implementation in an unrelated subsystem that already calls the
exact same real external system (the Jengo vault), compiles, and looks like a ready-made
reference, but gets the HTTP contract wrong. `src/Lango.Broker/VaultCredentialSource.cs`
(`Lango.Broker`, used for time-boxed DB/SSH credential brokering, never registered in
`Program.cs` which wires `FakeCredentialSource` instead) calls the vault with a different HTTP shape (method, auth header and parameter placement) than the one proven by the ops tool that is in active daily use across many sessions. Nothing in the codebase flags
`VaultCredentialSource` as broken; it simply has never been exercised against the real vault
(no test for it, not wired into DI), so a wrong assumption about the target API sits there
looking authoritative.

**Generalizable rule:** when refinement (or implementation) finds an existing same-repo client
that already talks to the exact external system a new interface needs to reach, don't treat
"compiles and targets the right base URL" as proof its HTTP shape is correct. Cross-check it
against a call site that is KNOWN to work in production (an ops tool used daily, a passing
integration test that hits the real endpoint) before recommending it as a reference - and say so
explicitly in the refined Technical notes if the two disagree, rather than silently picking one.
A dormant, never-registered, never-tested client is exactly the shape of code most likely to have
drifted from - or simply guessed wrong about - the real contract, precisely because nothing ever
exercises it to catch the mistake.

## Key relation

Sibling of [[refinement-ticket-technical-notes-can-cite-wrong-code-path-3142]] (same board,
same-day) and [[lango-3147-adr-misread-hardened-host-gates-onboarding-not-just-enforcement]] (a
pre-authored description can also misstate its own cited source, not just point at dead code).
Together these three establish that Lango's refinement risk surface has at least three distinct
failure shapes: (1) ticket cites dead code, (2) ticket paraphrases its own ADR wrong, (3) a
same-repo "helpful" reference implementation is itself unverified against the real external
contract. Check for all three, not just whichever one was caught last.

---
name: lango-3143-network-capability-interface-only-precedent-via-program-cs
description: Lango task 3143 (authorized_keys reconciliation) needed an outbound SSH read channel that does not exist anywhere in the codebase yet - checking Program.cs DI registration for sibling optional interfaces settled whether shipping an interface with no concrete implementation was an accepted scope boundary or a cop-out
metadata:
  type: project
---

Task 3143 (board 64, "Reconcile authorized_keys on target hosts against what Lango believes it
issued") asked for a reconciliation run that "reads authorized_keys from each managed SSH target".
Doing that for real needs Lango's own control-plane process to open an outbound, privileged SSH
connection to every managed target - a capability that does not exist anywhere in this codebase.
`ForcedCommandPep` runs ON the target as the sshd forced command and only ever receives inbound
connections; nothing in `src/Lango.Api`, `src/Lango.Broker`, or `src/Lango.Proxy.Ssh` opens an
outbound connection to a target host.

**The check that resolved it:** before deciding whether to add a real SSH client (a new NuGet
dependency, credential handling, host-key verification - all unverifiable in this sandboxed
environment and with no established pattern to copy) or to ship the read channel as a bare
interface, grep `src/Lango.Api/Program.cs` for whether the codebase's own sibling optional
capability (`IAuthorizedKeyInjector`, declared in `CredentialBroker.cs` with doc comments saying
"Injection needs a privileged channel to the target that Lango does not have in phase 1") is ever
registered. It is not - `CredentialBroker` is constructed with `keyInjector: null` in every call
site, same as `IDatabaseGrantIssuer`. That is direct evidence "ship the interface, leave it
unconfigured by default, document why" is this codebase's own established, accepted convention
for a phase-1 capability gap, not a corner being cut.

**What made it safe rather than a silent gap:** the reconciler's own read-result type has an
explicit `Reachable: false` state, and "unreachable" is one of this task's own required, tested
outcomes (a target that cannot be read must never be reported clean). So an unconfigured reader
degrades into the exact outcome the task already had to handle correctly, rather than into a new,
undocumented failure mode. That is the difference between reusing a precedent responsibly and
using it as cover: the unimplemented path still has to fail into a state the rest of the system
was already built to treat correctly.

**Generalizable rule for this repo:** when a Lango task's Technical notes assume a network/API
capability that doesn't obviously exist yet, don't guess at credentials/connection handling from
scratch. Check whether a sibling optional interface already exists in the same layer
(`CredentialBroker`'s constructor is the concentration point for these) and whether it's ever
registered in `Program.cs`. If the sibling is deliberately null-by-default with a documented
"phase 1 does not have this channel" rationale, matching that shape for the new capability is the
locally-correct call, not scope-shrinking - but only when the caller-facing behavior for the
unconfigured case is itself a tested, correct outcome, not a new blind spot.

See also [[lango-3208-dormant-sibling-client-wrong-http-contract]] for the opposite-shaped trap in
the same constructor (a dormant client that DOES compile and DOES call something, but gets the
contract wrong) - together they say: check what's actually wired in `Program.cs` before trusting
either "this interface must need a real implementation" or "this class that compiles must be a
safe reference".

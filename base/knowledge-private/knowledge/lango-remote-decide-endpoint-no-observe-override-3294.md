---
name: lango-remote-decide-endpoint-no-observe-override-3294
description: Lango's raw HTTP /api/v1/decide endpoint does not carry the Observe-mode allow-override or any "not enforced" flag - that logic lives only in the in-process EnforcementPoint.cs used by .NET PEPs, so any non-.NET remote caller must reimplement the Observe rule itself
metadata:
  type: project
---

Task 3294 ("Register jengo-workspace as a Lango target and route session-start traffic through
/decide") is the first Lango board-64 task to spec a REMOTE, non-.NET consumer of `/api/v1/decide`
(the Jengo Cloud Workspace portal, plain Node.js). Tracing the actual code path surfaced a real gap
in what the HTTP contract exposes, distinct from the three refinement traps in
[[lango-3208-dormant-sibling-client-wrong-http-contract]] (dead code / ADR paraphrase drift / wrong
reference contract) - this one is a genuine capability gap in the shipped contract itself, not a
documentation or refinement-quality problem.

**What ADR 0017 promises:** `EnforcementMode.Observe` computes the real decision, audits it marked
`NotEnforced = true`, and always allows regardless of what the policy said.

**Where that promise is actually implemented:** only in `src/Lango.Enforcement/EnforcementPoint.cs`
(`EnforceAsync`/`FinishAsync`), a client-side C# wrapper used by in-process PEPs like
`SshSessionPep` and `IntentApi`. `src/Lango.Api/Endpoints/DecideEndpoints.cs` - the actual HTTP
handler behind `POST /api/v1/decide`, the endpoint `RemoteDecisionClient` (and any external caller)
talks to - calls `LocalDecisionClient.DecideAsync` directly and returns the RAW computed
`DecideResponse` (`Effect`, `MatchedPolicyIds`, `Explanation`, etc.) with no `NotEnforced` field
anywhere in the wire shape. A target's `EnforcementMode` is never even read by the endpoint itself.

**Consequence:** a remote PEP that is NOT a .NET process wrapped in `EnforcementPoint` - i.e. any
consumer written in another language, like a Node.js portal - gets back the genuine policy
`Effect` (which could be `Deny`) for a target that is configured as Observe, with nothing in the
response telling it so. If such a caller naively acts on `Effect`, it can incorrectly block real
traffic on a target the operator explicitly put in zero-risk Observe mode - the exact outage
ADR 0017 was written to prevent. The caller has to already know, out of band (because it is the
one that set the target's mode when registering it), that Observe means "call decide, log the
result, act as if it always said Allow" - functionally reimplementing `EnforcementPoint`'s override
logic in its own language.

**Generalizable rule:** before speccing or building ANY non-.NET consumer of Lango's `/api/v1/decide`,
check whether the target it calls against is in Observe mode and, if so, write the "always allow,
just audit" rule explicitly into that consumer's own code - never assume the HTTP response already
encodes it. This applies to every future cross-language Lango integration on this board (SSH/HTTP
proxies for non-.NET targets, any Python/Node/Go script becoming a PEP), not just this one task.
If Lango ever grows more non-.NET PEPs, the missing `NotEnforced`/`EnforcementMode` field in
`DecideResponse` is the actual fix - worth a Lango-side ticket once a second remote-PEP consumer
makes the duplication cost visible twice.

**Secondary gap found on the same task:** Lango also has no self-service way to create a `Target`'s
paired PEP `ApiKeyEntity` yet - `TargetEndpoints.cs` has full CRUD for targets, but there is no
`ApiKeyEndpoints.cs` at all, and `DatabaseSeeder.cs` only ever seeds the built-in control-plane
target's own key path implicitly. Registering any new external Target for Phase 1 currently means
extending `DatabaseSeeder.cs` by hand, matching its existing `SeedControlPlaneTargetAsync` pattern,
rather than calling an endpoint - worth knowing before assuming a `POST` exists.

## Key relation

Sibling of [[lango-3208-dormant-sibling-client-wrong-http-contract]] and
[[lango-board64-workspace-tasks-cross-repo-premise-3297]] (this task is itself one of the
`3294-3298` cross-repo family that note describes - the seed task establishing Lango's role as
the workspace portal's decision point, which 3296/3297 build on).

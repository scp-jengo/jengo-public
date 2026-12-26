---
title: OpenShell Runtime Enforcement Adapter — Fase 0 design (task 4445)
source: JengoWork board 64 (Lango) task 4445, PR <github-org>/lango#30
type: pattern
date_integrated: 2026-09-29
tags: [lango, adapter-pattern, dependency-boundary, openshell, scoped-phase-work]
relevance_to_jengo: Reusable pattern for "compose a market-leading external system instead of building
  our own" tasks, and a concrete technique for verifying a multi-project .NET solution when one
  unrelated project has a pre-existing build break.
---

# OpenShell Runtime Enforcement Adapter — Fase 0 design (task 4445)

## Core claims

1. Lango's own domain model already *is* the "Django" role a task description can describe
   abstractly (owner of identity, delegation, policy, approvals, audit) — before reaching for a new
   abstraction, check whether the existing `Lango.Core`/`Lango.Policy` vocabulary already covers what
   the task calls by an unfamiliar name. Building a new layer *composing* an external system should
   still translate from the existing domain types (`Decision`, `Target`, `Endpoint`,
   `PolicyObligations`), not invent parallel ones.
2. `ExternalDenialSecurityEvent` (`src/Lango.Core/ExternalDenialSecurityEvent.cs`) already encodes
   most of the vocabulary a new "runtime security event" needs: tenant/session/task correlation,
   payload minimisation (a resource hash, never the raw value), risk scores, a route-switch/target-
   deviation flag. When a task asks for cumulative-action-risk or target-scope-deviation detection at
   a new layer, check this file first — reuse the *discipline*, even when the new layer needs its own
   type because the capability vocabulary genuinely differs (HTTP-only vs. file/exec/credential).
3. **One-way adapter dependency, mechanically tested.** When a task's acceptance criteria say
   "core domain must not depend on provider X" and "adapter must be swappable without migrating
   governance data", the concrete, verifiable shape is: adapter project references core, core never
   references adapter — and a test that walks `Assembly.GetReferencedAssemblies()` on the core
   assembly and asserts no adapter assembly name appears. This turns a documentation promise into a
   CI-enforced invariant; a future accidental coupling fails a test instead of surviving as
   undetected architectural drift.
4. **A "Fase 0 = design only" task still benefits from real, compiling, tested code**, not just a
   document. The trick for scoping it honestly: define the contract and the mapping logic for real
   (fully testable without any live infrastructure), but push the actual network transport to a
   provider behind its own narrow interface (`IOpenShellGatewayClient` here) with only a fail-closed
   null implementation shipped. That keeps the Fase-0-vs-Fase-1 boundary honest — nothing claims to
   talk to infrastructure that doesn't exist yet — while still producing something a reviewer can
   build, run, and trust rather than only read.
5. **`dotnet build Lango.slnx` failing does not mean your own change is broken.** When one project in
   a large multi-project solution has a pre-existing, unrelated compile error (confirmed here: a test
   double missing a newly-added interface method, from a same-day sibling task merged hours earlier),
   verify your own work with per-project `dotnet build`/`dotnet test` calls against only the projects
   you touched plus their dependents, rather than concluding the whole branch is broken. Confirm the
   break is pre-existing with `git show origin/<base>:<path>` before assuming your own diff caused it.
   File a quick, separate follow-up task for the unrelated break (a task, not a fix bundled into your
   own PR) so it doesn't silently block every other PR against the same base branch.

## Architecture

```
Lango.Core, Lango.Policy          (no reference to the adapter layer, ever)
        ↑
Lango.RuntimeAdapters             (reads Decision/Target/Endpoint/PolicyObligations,
                                    never referenced back)
        ↑
Lango.RuntimeAdapters.OpenShell   (the only project that knows OpenShell's own shapes;
                                    IOpenShellGatewayClient is the untested-until-Fase-1 seam)
```

`LangoDecisionTranslator.ToGrant(DecisionRequest, Decision)` is the one place that reads Lango's own
enums — worth remembering the trap found while building it: an HTTP action is `"METHOD /path"`
(`HttpEndpointResolver.BuildAction`), but an SSH command class or SQL statement class *also* contains
spaces (e.g. `"systemctl restart nginx"`), so a naive "split on first space and call it the method"
mis-parses non-HTTP actions. Gate any such extraction on `Target.Kind`, not on the mere presence of a
space in the action string.

## Implications for Jengo

- When a future task asks to "compose" or "integrate" a named external product into an existing
  Jengo-adjacent codebase, the default shape is: (1) a provider-independent contract package that
  only references the existing domain model, (2) a first concrete adapter behind its own transport
  seam with a fail-closed null implementation, (3) a mechanical dependency-boundary test, (4) a docs
  page with a literal mapping table from existing controls to the new provider's mechanisms. This
  generalises beyond Lango/OpenShell.
- The "verify per-project when the full solution has an unrelated break" technique applies to any
  .NET multi-project repo on this host and should be reached for before concluding a task's own
  changes are broken.

## Connections to existing knowledge

- [[lango-adr-numbering-collision-on-develop-merge-3150]] — this task hit ADR number 0036 cleanly (no
  collision), but the repo's ADR README index already has a known pre-existing gap (ADR 0033 appears
  twice on disk, `docs/adr/README.md` only lists one of the two) that nobody has cleaned up; worth a
  quick fix if a future Lango task is touching that index anyway.
- [[lango-vaultsecretresolver-3208-pr16-contract-verified-plus-deploy-gap]] — same shape of finding:
  a contract/interface layer can be fully real and tested while the live transport/deploy leg is
  explicitly deferred; both tasks used the same "seam interface + null/fail-closed implementation"
  technique.

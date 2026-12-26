---
name: lango-observe-notenforced-proceed-rule-unsafe-for-own-authority-peps-intent-api-4610
description: Lango's Observe-mode rewrite (every outcome becomes Allowed + NotEnforced) is only safe for pass-through enforcement points; one that acts with Lango-held credentials must refuse on NotEnforced. Task 4610 specified that gate.
metadata:
  type: project
---

JengoWork task 4610 (Lango board 64, security-scan intake), refined 2026-09-30.
Sequel to [[lango-remote-decide-endpoint-no-observe-override-3294]], which found that the Observe
override lives only in the in-process `EnforcementPoint` and is invisible to remote callers.

**The mechanism:** in Observe mode the enforcement point rewrites EVERY outcome (deny, approval-required, step-up) to `Allowed` with `NotEnforced = true`, and the documented rule is that a caller must treat such an outcome as "proceed". That rule is right for a pass-through HTTP proxy: Observe lets through traffic the caller could already send itself. It is WRONG for an enforcement point that acts on Lango's own authority (it executes with credentials the caller does not hold): there the caller would gain authority it never had. A source comment calling this deliberate had the reasoning backwards, because such an action has no separate path the caller could have taken.

**Design choice made in the spec:** gate on `outcome.NotEnforced`, not on the enforcement mode. Broker/Proxy outcomes are already enforced, so requiring a specific mode would be a product decision, not the security fix. The decision response header is set before the switch, so it must be overridden on the refusal. A sibling component with the same shape was noted but not assessed.

**How to apply:** when reviewing any enforcement point, ask one question: does the caller have its own route to the target? If yes, Observe = pass-through is fine. If Lango holds the credential and performs the action, `NotEnforced` must mean refuse-and-audit.

**Refinement-process notes (same session):** a PUT carrying name+description+scores did NOT auto-advance backlog to refined; the explicit status PUT was needed, as [[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]] predicts. First description draft was over the 2485-char cap; for security specs with nuance, budget the Technical notes to ~600 chars from the start. A GET by the task URL's hash id returned a non-JSON body: use the numeric id with `/api/v2/task/{id}`.

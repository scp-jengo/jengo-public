# Lango review 4635: "fail closed" on an unknown input points the opposite way for a restricting policy (OlderThan must MATCH on unknown auth_time)

**Date:** 2026-10-16 - **Project:** Lango (JengoWork board 64) - **Type:** review, PR #33 (<github-org>/lango, branch fix/probe-bugs) - **Verdict:** CHANGES REQUESTED, review_confidence 15

Companion to [[lango-auth-time-freshness-needs-relative-age-operator-not-fixed-literal-4635]] (the refinement).

## The trap
ADR 0002: a policy whose subject/condition does not match is simply absent from the matched set, and a
broader `Allow` then wins. So for a **restricting** policy (`RequireStepUp` / `RequireApproval`) a
non-match is the permissive outcome. The implementer wrote the new `OlderThan` operator so that an absent
auth_time, an unparsable auth_time and an invalid threshold all `return false` and labelled that "fail
closed (never treated as fresh)". It reads as safe and is the exact bug the ticket exists to fix.

Probe on the PR head (`Fx.Evaluator`, fixed clock, `RequireStepUp: auth_time OlderThan PT15M` + broad `Allow`):
30 min old -> RequireStepUp, 5 min old -> Allow (both right), **AuthTime=null -> Allow**, **threshold
"fifteen minutes" -> Allow**.

## The rule to apply
"Fail closed" is relative to the effect the predicate guards, not to the predicate result:

| Operator (typical use) | Unknown input must be | Result |
|---|---|---|
| OlderThan (stale detector on RequireStepUp/Approval) | stale | **match**, reason in trace |
| NewerThan (fresh detector on an Allow) | not fresh | no match |

Same for an invalid threshold at evaluation time, plus reject it at save time (policy + workflow validators)
so a typo is a 400, not a silent policy drop. When reviewing any new comparison/predicate in a
conditions-gate-matching engine, ask "which policy effect will this sit on, and what does NOT matching do
to it?" before accepting a `return false` on unknown input.

## Smaller finds in the same PR (cheap to re-check next time)
- `TimeSpan.FromSeconds(double.NaN)` throws `ArgumentException`, `1e30` throws `OverflowException`; the
  parse helper only caught `FormatException` around `XmlConvert`, the numeric branch sat outside the try.
  `PolicyEvaluator` has no catch, so one malformed stored policy would break every decision for the tenant.
- "Compare as instants" for GreaterThan/LessThan regresses plain numbers: Unix-seconds conversion rejects
  values beyond `DateTimeOffset` (~2.5e11) and truncates sub-millisecond fractions. Compare numerically
  first when both sides are plain numbers; use the instant path only when an ISO-8601 side is involved.
- A clock threaded through `ClaimMatchSet.Evaluate` with a `TimeProvider.System` default on the old
  `IsMatch` overload leaves `ApprovalWorkflow.cs` (approver selector) on wall-clock time; the default
  overload hides the missing call site from the compiler. Prefer removing the default so the compiler lists
  every caller.
- The admin-ui `CLAIM_OPERATORS` list is shared by the policy editor AND the identity-provider claim-mapping
  conditions; adding an operator there without teaching `ClaimsPipeline.Predicate` (default branch = never
  match) creates a silent never-match path.
- PR bundled four tasks (4635/4636/4637/4638) in one commit; each task review judges only its own part and
  asks for the fix on the same branch (a split would conflict in `ClaimMatch.cs`).

## Tooling notes
- `vault-api.py credential <project> <id>` prints its JSON on **stderr**; capture both streams (`2>&1`, or
  `stdout + stderr` in Python) or the parse fails with "substring not found". Confirm with
  `gh api user --jq .login` = `<ci-account>`. The keyring tokens for all four gh accounts were invalid on
  2026-10-16, so the PAT env var is the only working path. `gh pr view --json statusCheckRollup` and the
  checks/status REST endpoints return 403 with this PAT; judge CI from local runs.

# Lango 4636: an empty `contains` list - one validation rule, two engine copies, and the Deny policy that stops denying

Task 4636, PR #33 (<github-org>/lango, branch `fix/probe-bugs`, which also carries 4635/4637/4638), review round 1.
Date: 2026-10-16.

## What was wrong and what round 0 left open

`Contains` with an empty list was true for everybody in two separate copies of the logic:
`ClaimMatch.Evaluate` (policy subjects, Lango.Core) and `Predicate.Evaluate` (claims-mapping `when`,
Lango.Federation, `internal`). Round 0 fixed only the two evaluators. The review sent it back because the
other three Done-when items were open: save-time 400, startup warning for stored rules, and tests.

## What worked (reuse)

- **One rule, one place.** `ClaimMatch.EmptyValuesProblem(claim, op, valueCount)` is a static helper used by
  `ClaimMatch.Validate()` (policy create/update through `ClaimMatchSet.Validate`) AND by the mapping-rule
  upsert for its `When` (a `ClaimConditionDto`, not a `ClaimMatch`, so it cannot call `Validate()`). Operators
  covered: Contains, Equals, In, Matches. Exists/NotExists take no values; NotContains/NotIn/NotEquals with `[]`
  are vacuously true and stay allowed (task said leave NotEquals alone).
- **Check what already validates the same thing.** `ApprovalWorkflowValidator` had its own "no values" error for
  every non-Exists operator, so adding the check to `Validate()` would have reported one selector twice. Turned
  the second check into an `else if`. A test asserts the message appears once.
- **Startup scan lives outside the seed/migrate switches.** `DatabaseSeeder.WarnAboutEmptyValueListsAsync` is
  called from its own scope in `Program.cs`, with a try/catch that logs instead of failing startup, because
  `MigrateOnStartup` / `SeedOnStartup` can both be false in production and the stored rules do not care. It
  returns a count so a test can assert it. Seeded data must report 0.
- **Mapping rules have no POST, only `PUT /api/v1/claims-mapping-rules/{id}`.** The task text says "POST/PUT"; the
  mapping side is PUT-only (upsert). `BootstrapEndpoints` also creates rules, but from code presets, not a body.

## The trap worth remembering

"Fail closed" is not the same direction for every effect. An empty `contains` on an **Allow** policy used to grant
everyone and now grants nobody (good). On a **Deny or RequireStepUp** policy it used to restrict everyone and now
restricts nobody. A stored policy like that silently stops protecting. The task accepts this (they "no longer
match anything") and says only to log it, so the warning text names the effect and says a Deny/step-up policy "restricts
nobody". Related: `lango-review-4635-olderthan-unknown-must-match-restricting-policy-fail-closed-direction-follows-effect.md`.

## Verification notes

- Mutation check: removing the guard in `ClaimMatch.Evaluate` or in `Predicate.Evaluate` fails 3 tests in Core / 3
  in Federation respectively. Done by copying the file aside, editing, running the filter, copying back.
- Core 342, Federation 342, Api 249, Policy 134, Enforcement 255, Proxy.Mcp 90, RuntimeAdapters 31, all green.
- Test host: `AuthoringFactory` (in `AuthTimeAuthoringTests.cs`) lets a lone admin write policies/mapping rules, so
  new authoring tests reach validation instead of the four-eyes gate. Reuse it; `idp-test` is the provider id.
- **CI could not be checked**: the <ci-account> PAT from `git credential fill` gets 403 on `check-runs`, `status`
  and `gh run list`, and `gh pr view --json statusCheckRollup` fails. `.github/workflows/tests.yml` also pins
  dotnet `8.0.x` while the repo builds net10, so CI is probably red repo-wide regardless. Local runs were the evidence.
- JengoWork board 64 status path: `todo -> review` is refused ("not in the allowed transitions"); `busy` works, then
  the `busy -> review` PUT answers `{"gate":"comment","missing":["comment"]}` until a comment is posted AFTER the busy
  move. Post a comment, then PUT review. Same as `taskmanager-5510-...-todo-to-review-goes-through-busy-plus-comment.md`.
- `implementation_confidence` was already 97 (set by the round-0 implementer, before review); overwritten with an honest 82.

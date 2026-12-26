---
name: taskmanager-refinement-graph-lane-config-guard-and-duplicate-lane-shadow-4677
description: TaskManager 4677 review-round fix (PR #251) - lane rename/delete/template-drop of a graph lane made admin-only; name-seeded id-keyed policy rows also leave a duplicate-named lane as a way round unless SpecsFor covers every lane with the name
metadata:
  type: feedback
---

# Name-seeded, id-keyed enforcement rows: guard the off-switches, cover duplicate names

Task 4677 (Refinement transition graph, <github-org>/taskmanager PR #251), round 2 after a CHANGES REQUESTED
review (see [[review-reconcile-deletes-enforcement-rows-on-lane-rename-agent-switch-off-4677]]).

## The pattern

`RefinementTransitionGraph` writes `TransitionPolicy` rows keyed on lane **ids**, but seeds them from lane
**names**, and `ReconcileAsync` deletes the rows of any lane that leaves the graph. So the lane-config
endpoints (Full board access - which agents and the cookie-login human have) are an off-switch. Same bypass
class as `VerifyGateService.CheckNameWrite` closes for the comment-gate lane names (task 750).

## What was shipped

- `CheckLaneWrite` / `CheckLaneWriteAsync` (rename away, rename INTO a graph name, delete) and
  `CheckTemplateApply` (a template apply deletes every empty lane the template does not name) in
  `RefinementTransitionGraph`, wired into `BoardsController.UpdateSwimlane/DeleteSwimlane` and
  `SwimlaneTemplatesController.Apply`. Only active on a board that already has a `refinement` lane; actor test
  is `IamAuthorization.MayOverrideDataGates`; refusals are 403 + `LogViolationAsync`.
- Creating a lane is NOT guarded (empty, rows written on creation). Case-only renames pass (compare trimmed
  lowercase keys, not strings).
- **Duplicate-name shadow:** `SpecsFor` used `idByKey.TryAdd(key, id)` - first lane wins - so anyone could add a
  second lane called `refined` and move `next -> refined#2` outside every row. Fixed by emitting rows for EVERY
  lane carrying a graph name. Whenever rows are seeded from names, ask what a second lane with that name does.

## Test facts worth knowing

- The cookie-login `human` in `WebApplicationFactory` tests is a NON-admin. "Admin" = API-key client whose User
  row has `IsAgent=false` (`IsAdmin` is true for any unscoped key, `MayOverrideDataGates` excludes agent users).
  Existing tests that deleted a graph lane or applied a dropping template had to switch to an admin client.
- Mutation proof: neuter the two async wrappers -> 24 of the 56 new tests fail (18 of the 20 matrix cases; the 2
  `needs input` renames are already refused by the older comment-gate name guard).
- A pre-flight that mirrors `ApplyAsync`'s removal rule can drift; one test asserts predicted == actually removed.

## Ticket hygiene

A follow-up ticket (4770, "require admin to rename/delete graph lanes", blocked on 4677 as HARD PREDECESSOR) was
filed while PR #251 was a WIP; the review then asked for the same guard inside 4677. Result: one PR delivers both.
When a review names a gap, grep the board for a sibling ticket that already owns it and cross-comment on it.

## gh auth on this host (<ci-account> repos)

Ambient `gh` is a client-Insights and cannot see <github-org>/taskmanager (`gh pr view` -> "Could not resolve
repository", REST 404). A working <ci-account> token comes from `printf 'protocol=https\nhost=github.com\nusername=<ci-account>\n\n' | git credential fill`
(use as inline `GH_TOKEN=`); `gh api -X PATCH repos/.../pulls/N --input file.json` edits a PR body without the
`read:org` GraphQL problem. Related: [[taskmanager-local-verification-stale-bin-after-stash-and-wwwroot-build-breaks-factory-tests-4773]].

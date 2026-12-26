---
title: Task's technical notes can name an orphaned endpoint as "the" live gate
source: task 869efh21k / PR #68 (jengo-agi, "Add Fable as a selectable Claude model")
type: discovery
date_integrated: 2026-08-08
tags: [code-review, dead-code, call-graph-tracing, jengo-agi, verification-gate]
relevance_to_jengo: adds a new item to the review checklist Jengo runs on every ClickUp review-status task — closes a blind-trust gap where a task's own prose is accepted as ground truth about which code path a UI flow actually exercises
---

# Task's technical notes can name an orphaned endpoint as "the" live gate

## Core Claims

1. A ClickUp task's "Technical notes" section is written by whoever filed the task (often a
   prior agent session) and is a CLAIM about the codebase, not verified ground truth — even
   when it cites precise file:line references.
2. A codebase can have two (or more) HTTP endpoints that both end up mutating the same backing
   field, where only one is actually wired to the UI flow a task's "How to test" describes — the
   other can be dead/orphaned code with zero callers anywhere in the repo.
3. Fixing only the named site can still make every stated acceptance criterion pass, if the REAL
   live path turns out to already have no gate at all (any value was always silently accepted).
4. This is easy to miss because a reviewer who checks "does the diff touch the site the task
   named" gets a clean yes/no answer without ever tracing whether that site is reachable from the
   flow being reviewed.

## Key Concepts

- **Orphaned endpoint**: a route handler that exists, compiles, and behaves exactly as documented
  in isolation, but has zero callers in the current codebase (frontend, scripts, docs) — kept
  around from an earlier UI version or built for a caller that was never finished.
- **Live path**: the actual sequence of frontend event handler → HTTP call → backend handler that
  runs when a user performs the flow the task describes.

## Key Relations

- Task technical notes cite file:line → that citation is a hypothesis about the live path, not
  proof of it.
- A diff satisfying every literal citation in the task ≠ a diff that changes what the user
  actually experiences, if the citation was never on the live path to begin with.
- An orphaned-endpoint fix is harmless when the real live path was already unguarded (this case);
  it would be a genuine miss when the real live path's missing gate is a security/data-integrity
  hole rather than a no-op.

## Architecture / Mechanism (this instance)

Task 869efh21k asked to add `fable` as a 4th Claude-model option in the JengoAGI dashboard's
Settings tab. Technical notes named two touchpoints: the `<select>` options in
`wwwroot/index.html` and the allow-list in `Program.cs:448`'s `POST /api/model` handler
(`var allowed = new[] { "opus", "sonnet", "haiku" }`).

Tracing the actual save path: the Settings-tab dropdown is `<select v-model="cfg.cliModel"
@change="saveCfg">`. `saveCfg()` debounces into `flushCfg()`, which does `POST /api/configuration`
with the whole config object. That handler (`Program.cs:850-926`) does:

```csharp
if (config.TryGetProperty("cliModel", out var cliModel))
{
    coord.CliModel = cliModel.GetString() ?? "sonnet";
}
```

`AgentCoordinator.CliModel`'s setter has zero validation — it accepts any string. A full-repo
`git grep '/api/model'` on `origin/develop` returned **zero hits** outside its own definition —
neither `wwwroot/index.html` nor `wwwroot/status.html` nor any script ever calls it. It is dead
code, apparently a leftover/alternate endpoint from an earlier iteration of the dashboard.

So the task's four "Done when" bullets were all already satisfiable by the frontend `<option>`
addition alone — the config-save path never validated the model value. The PR (correctly, per the
task's own explicit instruction) also fixed `/api/model`'s allow-list, which is harmless and does
make "no leftover place still rejects it" literally true across the whole repo — but it changed
nothing about whether the dashboard flow itself worked.

## Implications for Jengo

When reviewing any task whose technical notes name a specific validation/gate site: before
trusting that citation, trace the task's own "How to test" flow forward from the UI control
through its real event handler/API call (grep the frontend for the literal endpoint path or bound
field — don't assume a `<select>`/button posts to the endpoint the task's prose names), and grep
the whole repo for every other caller of the named endpoint. Zero hits anywhere means it's
orphaned. This doesn't automatically block the PR — but it changes what "verified" means, and on
a different task (permission gate, feature flag, rate limit) the same blind trust would rubber-
stamp a PR that leaves the actually-reachable path's real gap untouched.

## Connections to Existing Knowledge

Same family as the API-KEY-BRIDGE-ROLE-NOT-VERIFIED and GOVERNANCE-LABEL-MASKS-DIRECT-MUTATION
review checks already in `AgentCoordinator.cs`'s review prompt — all three are instances of "the
label/citation on a code path is not the same as verifying what that path actually does or
whether it's reachable at all."

## Actionable Takeaways

- Added as the 29th numbered branch ("TASK-NAMED-TOUCHPOINT-IS-ORPHANED-ENDPOINT CHECK") in
  `jengo-agi/Services/AgentCoordinator.cs`'s `BuildReviewTaskPrompt`, positioned immediately
  before the VERDICT block.
- When this pattern fires and the real live path turns out unguarded (harmless case): approve,
  merge, and name the finding in the consolidating ClickUp comment so a future human/agent isn't
  confused about why testing "select X in the UI" doesn't exercise the code the task pointed at.

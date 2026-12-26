---
title: TaskManager deploy-verified gate (4767) round-2 review - an agent-proof gate must close every WRITER of every gate input, including bulk lane operations and the compared data field
source: JengoWork task 4767 (board 3), review round 2 of PR #255, 2026-10-03
type: pattern
date_integrated: 2026-10-03
tags: [taskmanager, review, gates, agent-bypass, swimlane-templates, merged-in-version, line-endings]
relevance_to_jengo: any reviewer or implementer adding an agent-only gate to TaskManager (or checking one already shipped) can reuse the "enumerate the inputs, then every writer of each input" list; two of the four holes found here were not lane-kind writes at all.
---

# Context
PR #255 gates agent Deployment -> Testing on a live version check. Round 1 found one hole (an agent could relabel a
lane's kind to/from `testing`). The implementer closed exactly that. Round 2 (this note) found three more holes in
the same PR plus one automation gap. See [[taskmanager-deploy-verified-gate-4767-testing-kind-relabel-review]]
for round 1 and [[review-gate-configuration-write-path-unprotected-taskmanager-task2]] for the original class.

# The method that found them
Name every INPUT the gate reads, then grep for every WRITER of each one (not only the controller endpoints the diff touches):

| Gate input | Writers checked | Result |
|---|---|---|
| lane kind (testing / deployment) | `CheckLaneKindWrite` (Add/UpdateSwimlane) | closed in round 1 |
| existence of the deployment lane | `DeleteSwimlane` **and `SwimlaneTemplateApplier.ApplyAsync`** (deletes every empty lane the template does not name; only needs board access) | HOLE: agent apply removed the lane, then review -> testing was 200 |
| the compared data (task `MergedInVersion`) | PUT `/api/items/{id}` and the v2 `PUT /api/v2/task/{id}` (applied BEFORE the status block, so it can ride in the moving PUT) | HOLE: `merged_in_version=1` + `status=testing` in one PUT moved a task whose build needed 412 against a board reporting 100 |
| board `VersionUrl` | one endpoint, admin human only | fine |

Template apply is the generic lesson: a bulk lane operation reproduces every per-lane guard's effect (delete, create with a
kind) without passing through any of them. Grep `Swimlanes.Remove` / `LaneKind =` across the whole API, not just BoardsController.

# Two further things worth knowing
- **A sweep that moves tasks must replicate the side effects of a normal move.** Every manual move into a testing-kind lane
  calls `TaskCheckTrigger.FireAndForget(id)` (check_url / check_assertion). The new background service moved tasks by writing
  `SwimlaneId` directly and skipped it. `TaskCheckTrigger` is a singleton and can simply be injected. Test: seed a task with a
  check_url pointing at a `TestHttpEndpoint` and assert the endpoint was hit after `RunOnceAsync`.
- **CRLF flip.** The round-1 fix commit rewrote BoardsController.cs and VerifyGateService.cs with CRLF (develop is LF, no
  .gitattributes), turning a ~90-line change into a 2,600-line diff. `git diff --stat` vs `git diff -w --ignore-space-at-eol --stat`
  shows it at once; fix with a byte-level `\r\n` -> `\n` rewrite, never with the Edit tool on a CRLF file.
- **`move-board` is the fifth move path and had no test** (its landing lane is the target board's first non-`none` lane, and the
  source lane's AllowedTransitionsJson must be empty or list it, else the allowed-transitions 403 fires before the gate). A test
  needs a target board whose first lane is relabeled testing via the DbContext.

# Fast probe recipe (10 minutes, no server)
Copy the PR's own test class header (factory + `HumanAsync/AdminHumanAsync/AgentAsync/NewBoardAsync/SeedAsync` helpers) into a
throwaway `ReviewProbe*.cs`, add one `[Fact]` per suspected hole that asserts the SAFE outcome, run it: a failing assert is a
reproduced bypass. `dotnet test --filter ...` output is ~35k lines of self-heal ALTER noise; log to a file and grep only
`^(Passed|Failed)!` and the `PROBE` lines. Then turn each probe into a permanent regression test and delete the probe file.

# Judgment call recorded
I fixed the holes on the PR branch and merged instead of sending the task back a third time: each fix was ~10 lines, mirrored an
existing guard (`DeleteSwimlane` refusing the deployment lane; round 1's gated-board scoping), and had a failing probe as its
test. jengo-agi PR #244 was approved but NOT merged: merge there is SelfDeploy (a live redeploy) and needs the owner's go-ahead.

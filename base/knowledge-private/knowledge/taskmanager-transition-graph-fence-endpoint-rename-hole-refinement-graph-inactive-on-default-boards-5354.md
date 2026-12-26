---
name: taskmanager-transition-graph-fence-endpoint-rename-hole-refinement-graph-inactive-on-default-boards-5354
description: TaskManager 5354 refinement - the own-lane rename guards of the three transition graphs leave the fence ENDPOINT lanes (refined/planned/todo) renameable by non-admins; per-graph endpoint lists differ, and the refinement graph is OFF on every default board because it keys on a lane called "refinement" that no template has
metadata:
  type: project
---

# Fence-endpoint rename hole: what each graph actually points at (task 5354, refined 2026-10-12)

Follow-up to [[taskmanager-refinement-graph-lane-config-guard-and-duplicate-lane-shadow-4677]] (guard for the
graph's OWN lanes) and the quotation wave (task 5257, PR #304, `QuotationTransitionGraph` doc comment has a
"known limitation" paragraph naming this hole).

## The bypass (verified by code read, not run live)

Policy rows are keyed on lane ids but seeded from lane names; `ReconcileAsync` runs after every lane rename and
deletes the marked rows a renamed lane no longer qualifies for, then re-inserts them on rename-back.
`BoardsController.UpdateSwimlane` (the ONLY place a lane is renamed - grep `lane.Name =`) only guarded the
graphs' own lane names, so a Full-access non-admin (agents never pass `MayOverrideDataGates`:
`IsAdmin && !IsAgentUser`) could: rename `planned` -> `x`, move a task `refined` -> `x`, rename `x` -> `planned`.
The human-approved quote (agents prepare, humans approve) is skipped.

## Per-graph fence endpoints (the non-obvious part)

| Graph | Own lanes (already guarded) | Fence ends OUTSIDE own lanes (the hole) |
|---|---|---|
| quotation | quotation backlog, quotation approval | refined, planned, todo |
| scheduling | prioritized, someday, soon, next | refinement, quotation, refined (+ the two quotation lanes) |
| refinement | next, refinement, needs input, quotation, refined | none |

- The refinement graph is **inactive on every default/v2/v2.1 board**: `IsActive` needs a lane literally named
  `refinement`, and the templates carry `refined` but no `refinement`. So `refined` is NOT protected by its
  "own lane" guard there - only the quotation/scheduling endpoint lists can cover it. When the refinement
  graph is off it also writes no rows, so there is nothing to bypass.
- Delete+re-add of an endpoint lane is not a bypass by itself (delete needs an empty lane, add reconciles at
  once); rename is. Renaming another lane TO an endpoint name only adds fences. Refinement kept both guarded
  anyway for uniformity with the own-lane rules (decision noted in the task comment).

## Refinement-pass lessons

- The filing agent had pre-set value 3 / effort 2 / intent_confidence 90 on a backlog task with zero comments;
  re-scored from this session's own analysis (5 / 3 / 82, urgency 3, risk 15).
- Description cap trap: three drafts over 2485 chars - build the text in a script that asserts length and
  re-GETs live status BEFORE the PUT, then diff the re-GET against the sent text (a `??` in my own text, the C#
  null-coalescing operator, tripped my naive mojibake check - use a non-ASCII test, not a `??` substring test).

## Update 2026-10-13 (review): PR #325 merged (a44a203), task testing, rc 84

- Shipped as one `TransitionGraphGuard` + a `TransitionGraphGuardSpec` per graph (label, IsLane, IsActive, FenceEnds);
  `UpdateSwimlane` stays the only writer of `Swimlane.Name`, so one async call each in rename, delete and template apply.
- Review checks that mattered: fence-end lists compared against the real `SpecsFor` fence rows (quotation: refined ->
  planned/todo; scheduling: FencedTargets), static-field init order (`FencedForwardTargets` is declared above `Guard`,
  so no null in the spec), and the 3 WorkflowPolicyEngine failures re-run on a throwaway worktree of origin/develop
  (same 3 fail there, so not caused by the PR).
- Tooling: the status PUT to `testing` first answered 200 with `{"gate":"comment","missing":["comment"]}` (no `err`
  key, no status in the body) - post the review comment first, then PUT. Python on Git Bash needs `C:/temp/...`
  paths; `/c/temp/...` works in curl but not in `python open()`.

---
title: TaskManager 5415 fix round - a template can ship typed lanes (LaneType/PhaseName carried through), the ready lane hops by phase NAME, and three sessions fix one bundled PR at once
source: JengoWork task 5415, <github-org>/taskmanager PR #367 review fix round, 2026-10-14 (TODO dispatch after CHANGES REQUESTED)
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, swimlane-template, typed-lanes, ready-lane, phase-name, template-generation, applier, concurrent-session, bundled-pr]
relevance_to_jengo: any task that wants a default-template lane to be typed (task 5397) or to auto-advance; and any CHANGES REQUESTED dispatch on a PR that bundles several tasks
---

# What the review asked and what was built
Review (see taskmanager-5415-pr367-default-lanes-edited-in-place-never-reach-seeded-template-and-kind-none-lane-has-no-stage.md)
wanted: a new template generation, a TYPED ready lane that really feeds the next phase, stage + rollup wiring, tests.
Built on branch work/5415-fix-round, pushed to feat/5415-5438-draft-ready-plan-blocked:
- V22Lanes/V22Transitions/V22TemplateName frozen byte-for-byte from `origin/develop` (generated with a script that
  `git show`s develop and renames, never hand-typed), "Code Project v2.3 (GKPQ0H)" = new DefaultTemplateName, five
  generations seeded, App.tsx preference list first entry v2.3.
- `LaneSpec` + `SwimlaneTemplateLane` carry `LaneType`/`PhaseName` (nullable columns + `TryExec` ALTERs in Program.cs,
  there are no EF migrations in this repo). They flow SeedTemplate -> template DTO -> capture (save board as template) ->
  SwimlaneTemplateApplier -> Swimlane, and DefaultBoardFactory.CreateAsync (the template-less path) copies them too.
- draft = backlog-type, ready = ready-type, both PhaseName "Draft"; prioritization backlog = backlog-type, "Prioritize".

# Non-obvious facts
1. **The auto-advance hop needs a PHASE, and a template has no per-board phase rows.** `ReadyLaneAutoAdvanceService`
   keyed only on `Swimlane.PhaseId` (WorkflowPhase rows, task 4359), which nothing seeds. Creating phase rows from a
   template would flip every new board's Phases view from the chip fallback to partial configured phases. The fix is a
   fallback on the denormalized `PhaseName`: next phase = first differently-named phase further along by lane SortOrder,
   target = its lowest-SortOrder backlog-typed lane. A configured PhaseId still wins (test pins it).
2. **Applying a template never retyped a matched lane** (LaneKind rule, task 3685), so applying v2.3 to an existing board
   (board 3) would have created `ready` typed but left draft / prioritization backlog untyped = no hop. The applier now
   does `match.LaneType ??= tl.LaneType; match.PhaseName ??= tl.PhaseName` - fills only nulls, never overwrites an admin.
   That makes "apply v2.3 to the board" the one reviewed rollout step.
3. **A kind-none lane named "ready" must be pinned to Draft by NAME in WorkflowStageResolver, but only while the kind is
   none** - a custom board's own "ready" lane of kind ready/inprogress keeps resolving through its kind (switch `case ... when`).
   EpicRollupService.Classify reuses the resolver (`StageOf == Draft` -> Refinement bucket) instead of a second name list.
4. HumanViewController.ColumnOf: a typed lane (any type except human-input/human-approval) is "explicitly not a human
   step", an untyped one derives. For the prioritization backlog both give "no card", so typing it changed nothing there.
5. Existing tests that pin lane counts/names: BoardsApiTests.Create_withoutTemplateId_..._noRegression (names + count) and
   DeployPipelineTemplateApiTests.TheV21Template_staysFrozen_... (counts per generation). A lane-shape change touches both.

# Process lesson: three sessions, one bundled PR
PR #367 bundled 5415/5438/5448/4599; its three CHANGES REQUESTED reviews dispatched three TODO sessions within ~5 minutes
(the 5448 worktree appeared 2 minutes before this one). Signals seen at Step 0: a sibling worktree named for ANOTHER task of
the bundle, the sibling tasks' date_updated seconds old. What worked: allocate own worktree off the PR head, post ONE PR
comment saying which issues this session takes (template generation + ready lane) and which it leaves (plan blocked,
merged_in_version, review-exit gate, the two DoD tests), `git ls-remote` before every push, push the shared scaffolding
(the template-generation freeze) first because the other sessions need the same one and will have to merge it.
Edit the shared PR body surgically, never rewrite it.

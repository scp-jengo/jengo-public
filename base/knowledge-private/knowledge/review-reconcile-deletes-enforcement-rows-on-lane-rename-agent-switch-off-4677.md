---
title: Name-keyed workflow gate whose reconcile DELETES its rows on lane rename/delete is an agent off-switch (TaskManager 4677)
source: review of <github-org>/taskmanager PR #251 (JengoWork task 4677, canonical Refinement transition graph), 2026-10-02
type: discovery
date_integrated: 2026-10-02
tags: [taskmanager, workflow-policy, gate-configuration-write-path, review-checklist, lane-rename]
relevance_to_jengo: a gate that is correct and fully tested can still be removable by the actor it constrains; precedent checks exist (task 750 CheckNameWrite, task 2 CheckLaneKindWrite) but a NEW name-keyed gate does not inherit them
---

# What happened

PR #251 writes the Next / Refinement / Needs Input / Quotation / Refined graph as `TransitionPolicy` rows
and activates it only on a board that has a lane named `refinement`. `RefinementTransitionGraph.ReconcileAsync`
re-runs after every lane add / rename / delete and DELETES marked rows that are no longer wanted. The 39 new
tests (every ordered pair on three move routes, human and agent) all passed, and were good tests.

Live probe (throwaway tests on the PR branch, reverted), as an agent with ordinary board access:

1. A transition outside the graph was refused, with the full set of graph rows present.
2. Renaming the hub lane succeeded and the graph rows dropped to zero.
3. The same forbidden transition then succeeded.
4. Renaming back restored the rows. Deleting the empty hub lane is the same off-switch.

# Why it slips through

- Lane rename/delete needs only Full board access (`RequireFullAsync`); only `needs input` is in
  `VerifyGateService.CommentGateLaneNames`, which is what `CheckNameWrite` reserves. `refinement`, `next`,
  `quotation`, `refined` are not.
- Policy rows are admin-only through `WorkflowPoliciesController` (`IsAdmin`), but here a lane rename is a
  side-effect DELETE of those rows: a privilege path the pre-PR code did not have. Enforcement was keyed on
  lane ids (rename-proof) until the reconcile made the name decide whether rows exist at all.
- The PR's docs listed it under "Known limits" as "someone with full access", understating that agents have it.
- The merged sibling 4491 (terminal workflow) is name-keyed with no rename guard either, so "matches the
  newest peer" was a real but weaker precedent than 750/2, which closed the same class after a live repro.

# How to apply (review)

- For any new gate keyed by lane NAME or LaneKind: probe rename and delete of every lane it names, as an agent,
  before approving. Also read `SwimlaneTemplateApplier` (template apply removes empty lanes without
  `CheckNameWrite`).
- Prefer designs where enforcement survives a rename (rows keyed by lane id, dropped only on an
  admin-authorised change) over growing the reserved-name list.
- A reconcile/self-heal that removes rows is itself a write path; ask who can trigger it.

Related: [[taskmanager-refinement-transition-graph-4677-policy-rows-closed-set-wildcard-outranked-move-board-gap]],
GATE-CONFIGURATION-WRITE-PATH-UNPROTECTED CHECK (review prompt, task 2), task 750 round 4 `CheckNameWrite`.

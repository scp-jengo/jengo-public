---
title: Marketing Machine (Lou) 4916 - block definition store refined: empty approver list is vacuously "approved", the slug-list test reads a doc that is still in an open PR
source: JengoWork task 4916 (board 86), refinement session 2026-10-04
type: project
date_integrated: 2026-10-04
tags: [marketing-machine-lou, board-86, jengo-knowledge, refinement, task-4916, approval-gate, vacuous-truth]
relevance_to_jengo: whoever implements 4916 (TODO dispatch) or reviews it; also any refinement that specifies an "all of these must approve" rule
---

# Task 4916 refined (backlog -> refined, value 21, effort 8, risk 25, intent_confidence 72)

## What was found while checking the spec against code and the 4852 doc

1. **"Approved when ALL approvers approved" is trivially true for an empty list.** The ticket and doc section 3.4 never say what
   `BrandBlocks:Approvers` empty means, and the usernames are still owed by the owner (doc open point 4). A naive
   `approvers.All(a => approvals.Contains(a))` would mark every item approved the moment someone edits and an approval row is read,
   leaking drafts to ordinary users. Added to Done-when: an empty list means nothing can become approved, plus a test for it.
   Pattern: for any "every member of a configured set" rule, write the empty-set behaviour and test it.
2. **Approve needs a user, not just a caller.** `ProjectAccessService.Caller` can be an API key with no owner user; approvers are
   matched on `User.Username`, so such a caller cannot approve. Stated in Technical notes.
3. **The slug-list test depends on a file that is not on develop yet.** The machine check compares `GET /api/brand-blocks` with the
   `<!-- slugs:start -->` block in `docs/brand-strategy-blocks.md`, which exists only on branch `docs/4852-brand-strategy-block-layer`
   (PR #42, open, task 4852 in review). First Done-when line now says merge PR #42 first.
4. **The newest schema precedent is not Program.cs inline SQL.** Context Registry (4866, merged) added entity classes, DbSets in
   `KnowledgeDbContext` and a static `ContextRegistrySchema.Ensure(db.Database)` called from `Program.cs`. The tests build the schema
   with `EnsureCreated()` on in-memory SQLite, so an entity-less raw-SQL table would exist in production but not in tests. Technical
   notes now point at that shape. `DesignDnas` (append-only versions, `VisualAssetsController.cs`) remains the revision pattern.
5. **Substrate decision D2 (PR #43) adds three constraints** that fit the doc already: slug is a stable node key (retire, never
   rename), definitions are data not code, revisions are append-only and carry the editor. the owner can still pick option B (hold 4916
   until knowledge-substrate Phase 2, task 4919); the default A means build now and migrate in Phase 6 (4923). Recorded as an open
   uncertainty in the score comment, not as a blocker.

## Mechanics worth keeping

- The task page URL carries a hash id (`/board/9cHsSr1SDx/task/1YuRDUkO0t`); `GET /api/v2/task/<hash>` returns the SPA index.html
  (HTTP 200, not JSON). Use the numeric id (4916). See [[jengo-live-meeting-suggested-tasks-3678-jengowork-api-numeric-ids-only-and-embedding-threshold-calibration]].
- `vault-api.py credential <project_id> <credential_id>` needs both ids and prints a banner before the JSON; parse from the first `{`.
  `gh` then takes the PAT through `GH_TOKEN`. The ambient `hosts.yml` token for <ci-account> was invalid on this host today.
- A 2485-character description cap against a spec that gained four constraints took three trim rounds (3152 -> 2735 -> 2613 -> 2470).
  Budget per section up front (Problem ~200, Solution ~300, Done-when ~1100, test/review ~450, notes ~400) and cut wording, not
  constraints. Sibling tasks on this board already sit at 2400-2470.
- Bash tool: an unquoted `C:\\projects\\...` argument loses its backslashes (`projectsjengo...`). Use PowerShell or forward slashes.
- A commit in this shared repo must use `git commit -m ... -- <paths>`; another session had staged files in the same clone.

## Connections

- [[marketing-machine-lou-4852-block-layer-design-14-blocks-definition-store-4916-jk-code-gaps]] (the design doc this task builds)
- [[jengoknowledge-substrate-phase0-audit-4865-facts-unused-vocabulary-per-project-lou-chain-overlap]] (decision D2)
- [[marketing-machine-lou-board86-dependency-chain-and-demo-walkthrough-refinement-4858]] (chain 4852-4859)

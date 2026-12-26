# TaskManager 6207: access cascade down the folder/Project tree (slice 2 of 5799), gap analysis

Date: 2026-10-21. Dispatch: prioritize backlog (score-first, wrapped in the generic TODO prompt; no code, no worktree, no PR).
Result: V13 / E21 / U5 / IC72, rationale comment 31667, `PUT status="prioritize ready"` landed in `schedule backlog` (no confidence hold at IC 72).

## What the code looks like today (read on PR #561 branch `feature/5799-project-hierarchy-placement` and develop 536cb92b)

- A share on a folder or Project (`SharesController`, `docs/projects-sharing.md`) is a SNAPSHOT: one `BoardGrant` per board that is at home in the scope and on which the caller holds `full`, `SourceType` folder|project, `SourceId` = container id. Nothing is stored on the container itself, so a board placed later gets nothing and a Project moved out keeps its rows.
- `BoardAccess` is the materialised effective row (highest level over the user's `BoardGrant` paths); `BoardSharing` (static class, 222 lines) is its only writer (`GrantPathAsync`, `RevokePathAsync`, `RecomputeAsync`, `WouldOrphanBoardAsync`). Readers are `BoardAccessExtensions` plus about 40 controller/service files (WorkItemsController 56 hits, BoardsController 43, ClickUpV2Controller 19, ...). Keeping `BoardAccess` as the materialised result means those readers do not change: this is what keeps the estimate at 21 instead of 34.
- Project membership (`ProjectMember`) is NOT a path: it only decides which Projects show in the sidebar (`VisibleProjectIds`). Root folders (slice 1, `Folder.RootScope` sentinel in `ProjectId`) are visible via `VisibleRootFolderIdsAsync` = folders above a Project the caller can see; changing one is an admin call.
- Placement writers a stored grant has to hook (each must trigger a recompute for the affected boards, or a Project moved out of a granted folder keeps access): `ProjectPlacement.PlaceBoardAsync` (BoardsController 380/522, ProjectStructureController 233), ProjectStructureController 180/225 (place/move board), ProjectsController 183-184 (Project move) and 393/452 (link accept / unlink), FoldersController 149 (folder move) and 188-197 (folder delete re-parents boards, folders and nested Projects), ProjectStructureController 145 (folder move), `BoardSharing.ForgetBoardAsync`, `DefaultBoardFactory` 652 (new board).
- Existing isolation test scaffolding to extend: `SharingTestFactory`, `ProjectSharingApiTests`, `ProjectSharingSchemaTests`, `RootFolderApiTests` (PR #561), `PendingBoardAccessApiTests`.

## Open design points (defaults chosen in the comment, to confirm at refinement)

1. Who may set a container grant. The per-board rule "caller holds full on every board" cannot apply to a grant that also reaches future boards. Default: Project owner/admin; IAM admin for root folders.
2. Old snapshot shares: do NOT auto-promote to inheriting grants (it would widen access past what the sharer previewed); offer a convert action in the Access dialog.
3. A board only LINKED into a granted container: grant does not reach it (same as the `linked_board` exclusion today); home decides.
4. Restricted boards still inherit; the switch only removes the admin override.
5. Customers, agents, scoped keys cannot hold container grants.
6. Ancestor walk through Projects nested in Projects depends on the open decision in the slice 3 ticket (Project-in-Project-folder, options a/b/c).

## Sequencing

Slice 1 (PR #561, root folders) was still an open DRAFT on 2026-10-21 and 5799 itself sat in `execute backlog`; slice 2 builds on its `Folder.RootScope` model, so refinement should wait for that merge. Slice 3 (6208, boards at the root + drag and drop) is created in parallel and also open. Overlap: 5798 (folder rename/move needs access to a board in the folder): the name-only visibility rule must match.

## Likely PR split

PR A: stored grant table + one recompute from the ancestor chain + hooks at the writers above + move preview/confirm + audit rows + isolation tests. PR B: Access dialog with provenance, name-only ancestors on the remaining read paths (board search, All Tasks, approvals, presence), docs.

Related: [[taskmanager-6190-project-top-level-container-gap-placement-only-config-on-board-triaged-v55-e21-u8-ic70]], [[taskmanager-score-pass-values-snap-to-fibonacci-scale-write-comment-after-put-5989]].

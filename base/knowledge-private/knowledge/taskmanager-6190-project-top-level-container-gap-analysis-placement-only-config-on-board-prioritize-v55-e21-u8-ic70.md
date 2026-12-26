# TaskManager 6190: "Project becomes the top-level container" - what already exists, what is missing (2026-10-21)

Task 6190 (JengoWork board 3, meeting 6SS8RT, the owner + a team member, 08:01-08:10 UTC) asks for a Project that holds
several boards: a coding/sprint board, an epic board and a service desk board. Triage dispatch (`created ->
prioritize backlog`). The task arrived pre-seeded V55/E21/U8/IC80 by the ChatGPT connector; I kept V/E/U, set
IC 70, posted comment 31242, moved `prioritize ready`, which auto-advanced to `schedule backlog` in the same call.

## Gap analysis (read from the 5674 worktree, docs/projects-api.md, Models/ProjectEntities.cs, Models/Entities.cs)

Already shipped, so the design doc must build on it and not redo it:
- Projects phase 1-3 (4821 / 4822 / 4823): root `Project`, `ProjectBoard` placement (home + linked), nesting (5972),
  members, sharing, API + MCP, All Tasks Project filter.
- Board types (5264 / 5266, PR #309, v435): `Board.BoardType` = code | noncode | epics | support, with a default lane
  template per type (Epics Board template, 6 lanes).
- 5674 (PR #557, in flight): human board type + epic status derived from sub-tasks. Its design doc is
  `docs/board-types-and-epic-lifecycle.md` on branch `5674`.

Missing (this is the real scope of 6190):
- `Project` is documented as "a PLACEMENT and VISIBILITY scope only - it never grants or removes access". It carries
  no workflow or integration settings. Repo link, `AgiMonitored`, `KnowledgeProjectSlug`, `ClickUpListId`, DTAP strategy
  and `SwimlaneTemplate` all live on `Board`. "The project becomes the thing that has the project and not the board
  anymore" most likely means moving these to the Project (data-model change, touches API, MCP, AGI sync 4160).
- No "slot" per board type inside a Project (one sprint board, one epic board, one service desk board) and no
  scaffold when a Project is created.
- No migration mapping of existing boards to Projects beyond the default "a client project" Project.

## Open questions left for the design doc
1. Settings move to the Project, or only a Project landing page over existing boards.
2. Three boards created with the Project, or on demand.
3. Which existing boards go under which Project (needs the owner/a team member).

## Siblings from the same meeting
6191 (epic boards auto-follow sprint sub-tasks + roadmap) overlaps 5674's epic status derivation and done cascade;
6192 (service desk board) has its agent side in task 6187 on board 1. Neither duplicates 6190.

## Mechanics seen again
- An IC-only `PUT /api/v2/task/{id}` on a fully pre-seeded task leaves the status untouched (activity: "edited
  Intent confidence 80 -> 70"). Posting the comment did not move it either this time.
- `PUT status="prioritize ready"` answered 200 without `err`/`gate`; the returned task already read `schedule backlog`
  (auto-advance), the activity feed shows `prioritize backlog -> prioritize ready` only. A comment written without a
  destination ("Next: the design document ...") stays true; same lesson as 5989 / 6082.
- Lowering IC below 80 set no `advance_hold_stage` here (checked on the final GET).

Related: [[taskmanager-score-pass-seeded-scores-comment-post-auto-advances-lane-6082]], [[taskmanager-6044-a team member-ride-app-ticket-prefilled-scores-chain-advance-next-step-not-in-transcript-ic55]].

# JengoWork 6088: DoD/DoR guide - the ticket's premise was wrong in three places, and a parallel PR existed

Task 6088 (board 3, execute lane, 2026-10-21): "document the DoD and DoR for JengoWork in JengoKnowledge". The deliverable is `topics/jengowork-dod-dor.md` (this repo, commit b090b3c) and the same file in the JengoKnowledge project `taskmanager` (file 682). This note keeps what a later session needs to update it or answer questions about it.

## Where the real rules live (the ticket pointed at the wrong file)

- `PlanBlock.cs` has NO DoD logic. `ReasonAsync` there explains why a task was parked in the "plan blocked" lane. The checks are in `VerifyGateService.cs`: `CheckScores` (score gates by lane KIND), `CheckChecklist` / `DorCheckPasses` / `DodCheckPasses` (checklist rows), `CheckDorConfigured` / `CheckDodConfigured` (the "none configured" fences), `CheckHumanSignOffAsync`.
- Board 3 is fully phase-typed, so every gate resolves through `PhaseTypeGates.GateKind` (prioritize -> intake, refinement -> refinement, plan -> ready, execute -> inprogress, review -> review, testing -> testing, deploy -> deployment; schedule, quotation, acceptance, obsolete, custom fall back to the stored lane kind). Simulating `CheckScores` over the live lanes gives: four triage scores first needed leaving Schedule (and again leaving Quotation), `implementation_confidence` entering review, `review_confidence` entering testing/acceptance.
- Live rows: `GET /api/boards/3/dor-items` (3 rows: has_description on `quotation backlog`, has_description + has_quoted_cost on `plan ready`) and `/dod-items` (4 rows on `done`). The has_quoted_cost row is skipped because board 3 has `quotationEnabled=false` (task 5539).

## "test_confidence >= 80" is not a DoD rule

The DoD only checks that `review_confidence` / `test_confidence` are NOT NULL. 80 is `ConfidenceStages.DefaultThreshold`, the per-board per-stage auto-advance threshold (`GET /api/boards/3/stage-thresholds`, all five at 80, none configured): an agent score at or above it advances the task, below it sets an advance hold for human approval. Task 5599 even fills a null review/test score with the threshold when a task enters acceptance, and a human Accept fills it with 90 (task 5666). So a ticket or answer that says "DoD needs 80" is wrong.

## The JengoKnowledge side

- Board 3 has `knowledgeProjectSlug=taskmanager`, but that project holds no `definition-of-ready.md` / `definition-of-done.md`, so `CollectChecklistGateViolationsAsync` falls back to the DB rows. Editing a JK document does not change a board 3 gate. NEVER upload files with those two exact names to a gate-linked project without a ```rules block: `KnowledgeGateCacheService` parses exactly those names (a document without a rules block would zero the gate rows and trip the "none configured" fence). My guide uses a different file name on purpose.
- Upload recipe that worked: admin key from the vault, `POST /api/projects/taskmanager/files` multipart (`file`, `fileType=Derived`, `commitMessage`), read back with `GET .../files/{id}/content` + `cmp`, chunks appear within ~20 s (`/files/{id}/chunks`). The search route is `GET /api/projects/{slug}/search?q=` (NOT `/api/search`, that answers the SPA HTML). Chat: `POST /api/projects/{slug}/conversations` then `POST .../conversations/{id}/messages` (SSE, body `{"content": "..."}`); delete the throwaway conversation afterwards (204).
- Unverified lead, not tested: `KnowledgeDocumentWriter.WriteFileAsync` posts JSON `{path, content}` to `POST /api/projects/{slug}/files`, but that action takes `[FromForm]` multipart (`IFormFile`), so the board-creation document write may answer 415 and only log a warning. Worth checking when task 6029 (make JK the source of the DoR/DoD) is built.
- Develop vs live: `description_in_english` (task 5906) is develop-only; live was v831 (sha 26a1cd97) when the guide was written.

## Process miss and the parallel session

Step 0 asks for a PR search on the BOARD's repo. This deliverable lived in a different repo (jengo-knowledge-private), so I skipped `gh pr list --search 6088` on `<github-org>/taskmanager` and only found out at the end that PR #688 (`task/6088`, author owner, opened 18:29:53Z, EIGHT MINUTES BEFORE the 18:38 dispatch) already held a differently scoped page, and a jengo-agi session had posted its "Done" comment and moved the card to review backlog at 18:40. The two were complementary, not equal: #688 is a taskmanager docs page with three errors (manual empty-check-type items "block a move" but the API rejects an empty type and unknown types pass; `PATCH` route does not exist, it is `PUT`; JK-stored rows claim does not hold for board 3), and its claimed mirror `guides/definition-of-done-and-ready.md` never reached origin/main. I left a PR comment and one task comment, no status or score write.

Rule: run the PR search (and `git worktree list`) on the repo the BOARD maps to, whatever repo the deliverable goes into; check `GET /api/items/{id}/activity` and the comment list again right before writing anything.

## Addendum 2026-10-21 (second dispatch, same task, card already in review backlog)

A TODO template fired again at 19:03Z via the automatic fire retry (task 5524) although the card already sat in `review backlog` and the guide was shipped. The useful move was not to redo the guide but to treat PR #688 as the open PR: it was `CONFLICTING` (develop moved, only `AGENT_PROGRESS.md` conflicted, keep both sides) and carried the three factual errors listed above. Merged develop, fixed the page (no manual rows, `PUT` edit route, board 3 reads DB rows, mirror claim dropped from page and PR body), pushed to `task/6088`, PR is MERGEABLE. Fix the PR body through `gh api -X PATCH repos/<o>/<r>/pulls/<n> -F body=@file` (gh pr edit breaks on the classic PAT without read:org).

JK access facts worth keeping: the search route needs a bearer admin key (an `X-Admin-Key` header answers 401, same as no auth). The vault helper prints a banner before the JSON, so a plain `json.loads` of its output fails; parse from the first `{` and never print raw output in a fallback branch, because it contains the secret.

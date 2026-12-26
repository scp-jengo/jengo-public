# JengoKnowledge company wiki (task 5044): third ask for the same feature, narrowed to the real gap

## Core Claims
- Task 5044 ("Wikipedia for our own company", meeting 2026-10-07) was the THIRD request for one thing. 3080 (board 40, 2026-09-09, team wiki UI + seeding, todo), 4474 (board 75, 2026-09-29, deliverables wiki, blocked on a dead <ci-account> PAT) and 4287 (backend, shipped as PR #19) already cover the base. Refining 5044 as a fresh wiki spec would have created a competing plan.
- the owner's premise "JengoKnowledge has folders, versioning, RAG and a git interface, so it is the natural foundation" is true of the DOCUMENT layer (FileRecord/FileVersion, ChunkingService, GitMirrorService), not of the WikiPage layer. Verified on origin/develop: WikiPage.Version is only a counter, `WikiController.Upsert` overwrites Content (no history table), wiki pages are not chunked/embedded, and `GitMirrorService` materialises only `files/`, `websites/`, `graph/`. There is also still no wiki frontend (the Tab union in `ProjectPage.tsx` is files/entities/ontology/chat).
- Disposition used: refined (not needs input) as a follow-up with HARD PREDECESSOR 3080: [[links]] + backlinks, page history with restore, wiki search, section landing pages, Write-scope publishing. Storage choice (keep WikiPage table, do not convert pages to documents) and open publishing were written as vetoable assumptions in the comment, not as a bounce.

## Mechanism / How it was found
1. Local checkout `<jengo-root>-knowledge` was 24 commits behind origin/develop; all reads went through `git show`/`git grep origin/develop` (with `MSYS_NO_PATHCONV=1`).
2. A repo-wide grep for "wiki" found `WikiController` immediately, which is what exposed the "backend exists, UI does not" shape.
3. The memory/knowledge index already held the 3080 refinement note; GET on 3080, 4474, 4287 (+ comments) confirmed the overlap. Board 75 sibling title scan also surfaced 4570 (file version history UI, blocked): related but a different table, so not a predecessor.

## Implications for Jengo
- For any "build X on top of app Y" idea ticket: before drafting, GET the sibling tasks across boards by noun ("wiki"), not just the same list. 3080 sat on a different board (40) than 5044 (75).
- Check what the ticket's praised foundation features actually attach to (which entity/table), not just that the app has them.
- Description hard cap 2485 chars bites on a 6-section spec with 7 checkboxes: build the payload in a script with a length assert and trim the Technical notes first.

## Connections
- Memory: team-wiki-3080-refined-jengoknowledge-chosen-wiki-ui-missing-shared-with-4474 (same UI gap).
- Skill pitfalls: sibling-ticket scope-overlap check (3925/3926), recent-shipped-duplicate check (1007).

## Actionable takeaways
- 5044 is `refined`, value 13, effort 13, intent_confidence 66, risk 15. Next dispatch is blocked until 3080 ships the wiki UI.

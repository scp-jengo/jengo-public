# TaskManager 5982 - "DoR and DoD editable in Jengo Knowledge, linked from board" is mostly shipped (5256); the gaps are links, backfill and a dead editor

Triage pass 2026-10-20 (prioritize backlog -> scored V8 / E5 / U5 / IC72, no hold). Read from `origin/develop` of
`<github-org>/taskmanager`; the local clone is 551 commits behind on `main`, so `git grep origin/develop` instead of grepping the working tree.

## What already exists (do not rebuild)

- Task 5256 (PRs #497/#498/#499, status `acceptance`) writes `definition-of-ready.md` and `definition-of-done.md` into a board's linked
  JengoKnowledge project on board creation (`KnowledgeDocumentWriter`), each with a fenced ```rules block.
- `KnowledgeGateCacheService` polls every 60 s per linked board; on a version change it re-parses the block. A parse error keeps the last good copy and
  sets `ErrorMessage`, which the board notices endpoint surfaces. `VerifyGateService` reads the cache first and falls back to the DB rows when the cache is empty.
- Writes happen only on ENTITLED boards (`KnowledgeLinkActiveAsync`) and only at creation. Boards created earlier (board 3, `knowledgeProjectSlug = taskmanager`)
  keep DB rows only: `/api/boards/3/dor-items` = 3 rows, `/dod-items` = 4 rows.
- A board with a linked project already shows an icon in the `BoardView` header, but it opens the project ROOT
  (`<internal-url>{slug}`), not the two documents.

## The real gaps

1. No deep link from the board to the DoR / DoD documents (only the project root).
2. No backfill: pre-5256 boards have no documents, so "edit it in Knowledge" is impossible for them.
3. The lane-settings DoR/DoD editor (`ChecklistGateSettings.tsx`) edits DB rows; on a linked board the cache wins, so those edits silently do nothing once documents exist.
4. `docs/checklist-gates.md` still says both checklists live in the TaskManager DB, not in JengoKnowledge (stale since 5256).

## Wording trap in the ticket

The meeting summary says the DoR "already exists as its own task". It is not a task: it is DB rows (and, for new boards, a Knowledge document). the owner's follow-up
comment on the ticket narrows the scope to "surface and link the existing DoR/DoD", which matches the code. Inline editing inside JengoWork would be a much bigger
build (about effort 13); the recommended default is a deep link plus Knowledge's own editor.

## Not verified

Whether the Knowledge project for board 3 holds the two documents: no Knowledge admin key is reachable by `vault-api.py` on the dev server (`jengoknowledge`,
`jengo-knowledge`, `knowledge` are all unknown services), so that read needs the UI or a key.

Related: [[taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944]]

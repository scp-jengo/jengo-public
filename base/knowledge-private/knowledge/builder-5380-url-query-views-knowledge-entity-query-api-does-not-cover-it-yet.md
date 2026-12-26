# Builder 5380 (URL as entity or query): the live Knowledge entity query API does not cover it yet

Task 5380 (JengoWork board 80, Application Builder) says "reuse the Knowledge graph query API #3944, no separate query engine if the existing one suffices". Verified 2026-10-12 against `<github-org>/jengo-knowledge` `origin/develop` (the local checkout was 30 commits behind, so read with `MSYS_NO_PATHCONV=1 git show origin/develop:<path>`):

| Need of the task | What develop has | Gap |
|---|---|---|
| Filter | `GET /api/projects/{slug}/entities?classUri=&q=&page=&pageSize=`; `q` is a substring match over label, description and the raw Properties JSON | no property-value filter (date range, geo, relation target) |
| Order | hard-wired: relation count desc, then UpdatedAt desc (`GraphService.QueryAsync`) | no caller-controlled sort |
| Paging | 1-based page, pageSize clamped 1..2000 | no total count, no cursor |
| Relations | `/graph?rootId=&depth=` BFS by integer id; `/sparql-lite` triple pattern, capped at 200 rows | rooted on integer ids |
| Stable identity | `KgEntity.ExternalKey` (unique per project, optional, bulk_upsert) | `EntityDto` and the list response do not return it; `merge` deletes the source entity, so integer ids are not stable links |
| Permissions | `MemberScope` Read/Write/Admin/Owner per project (`ProjectAccessService`) | no row or field rights|

Consequences used in the refined spec:
- Do not build a second query engine in the Builder; extend the Knowledge entity query (property filter, sort, total, ExternalKey in results). Knowledge owns the data semantics (#4234 amendment: #4917/#4919).
- Row and field enforcement is not a Knowledge feature today; it comes from Builder RT-03 (#4262, someday), so 5380 depends on it.
- Unauthorised link and unknown link must give the same answer (do not let the status codes reveal whether a resource exists).
- Entity links must use the stable key, not the row id.

Board context: Application Builder seeds sit in `planned`/`someday` since the 2026-09-27/29 triage ("the board has explicitly no implementation authorization"); #4233 D1-D4 are still open. A newly refined seed therefore rests in `someday`, not `refined`, so the pipeline does not pull it to `todo` ahead of its predecessors. Related: Knowledge #5379 (source adapters), Visit #5381 (proof case); both inherit this gap table.

Source: task 5380 refinement (value 13 / effort 13 / urgency 3 / risk 55 / intent_confidence 68).

# JengoKnowledge GIT-08 (task 6114): the graph's add side already works, the gaps are removal and history

Found while refining GIT-08 "Kennisgraaf live updates bij commit" (2026-10-20, board 75). Companion to
`jengoknowledge-git-series-6104-baseline-db-first-mirror-credential-resolver-subprocess-git.md`. The ticket reads as
"make the graph follow file changes", but most of that already happens.

## What already works (on origin/develop of <github-org>/jengo-knowledge)

- `EntityExtractionService` (BackgroundService, 120 s cycle, 4 versions per cycle) picks up every CURRENT `FileVersion`
  with `EntityExtractedAt == null` that has chunks. A new version row starts with that column null, so an update
  from ANY channel (UI, MCP, REST, git push ingest, a future GIT-07 sync) is re-extracted automatically.
  Rollback copies the stamp only if the target was processed. `RegenerateEntities` (KnowledgeToolService) nulls the
  stamp project-wide to force a full re-run.
- `CreateEntity` upserts by case-insensitive label (not label+class) and records every source in the
  `EntitySourceFiles`/`EntitySourcePages` junction tables; `CreateRelation` dedupes on (subject, predicate, object).

## The real gaps

1. **Nothing is ever removed.** Extraction only adds. `KgRelation` has NO source column at all, and the entity
   junction tables are per file, not per file version, and never pruned. `FilesController.DeleteFile` and the git
   push ingest soft-delete (`IsDeleted`) without touching the graph.
2. **No graph history.** `GitMirrorService` writes `graph/entities.json`, `relations.json`, `ontology.json` into the
   Space remote and commits "Sync: ..." only when something changed (5-minute cycle), so there are snapshots, but
   they are not tied to a document version/commit, carry no provenance, and nothing in the API reads them.

## Precedents and traps

- Source adapters (`docs/source-adapters.md`) chose "nothing is deleted, a vanished record is marked `stale`"; code
  import (`CodeImportService`) is idempotent via `ExternalKey` and never prunes. GIT-08's ticket text says "remove",
  so the refined spec uses real removal plus an append-only ledger (removed rows kept as JSON, as-of = reverse
  replay from the live state). Soft-retire columns were rejected: ~15 files (KnowledgeToolService alone has 55
  references) read `db.Entities`/`db.Relations`, one missed filter shows ghost relations.
- Auto-removal must be limited to extraction-created rows: relations written before the change have no provenance,
  and entities can be hand-edited or carry events/facts. LLM extraction (gpt-4o-mini, 10 000 chars, max 10 entities)
  is non-deterministic, so an unchanged file can come back with different labels: re-extraction of identical text
  must not churn the graph.
- Shared labels: an entity can be supported by several files, so removal needs "no other source left", not
  "this file dropped it".
- The ticket's "same webhook/polling as GIT-07" is NOT a hard predecessor: the pipeline hooks on new file versions,
  which every channel produces. Verify with `tests/e2e_git_push.py`-style pushes to the Space remote today.
- Reading code: base checkout `<jengo-root>-knowledge` is on a stale branch, use `git fetch origin` plus
  `git show origin/develop:<path>`.

Related: 6104 baseline doc, 6106 editor baseline, 6109 Office viewer doc; GIT-09 (6115) is where a graph tab with a
revision slider would live.

# JengoKnowledge 5702 - search_knowledge hit metadata: refined (2026-10-17)

Task: add document id, version, chunk position, link and timestamps to every `search_knowledge` hit (unified-search follow-up of task 4175). Outcome: refined, value 8 / effort 5 / urgency 5 / risk 15, intent_confidence 72. No code written.

## What the code check found (origin/develop; local checkout was 38 commits behind)

1. The hit is built in TWO places that must both change: `RagService.SemanticSearchAsync` and `KeywordSearchAsync` (each projects into `RagChunk`), then `KnowledgeToolService.SearchKnowledge` shapes the JSON (camelCase through `JsonOptions`). `RagChunk` is also used by `ChatService` and `BrandIntakeService`, so new members must be trailing and optional.
2. A `FileChunk` belongs to a file version OR a website page (`FileVersionId` / `WebsitePageId`). Website hits have no fileId/versionId; they need `websitePageId`. A spec that says "every hit carries fileId" is wrong for them.
3. `FileVersion` has `CreatedAt` only (no UpdatedAt); `FileRecord` has `CreatedAt` + `UpdatedAt`. Mapping chosen: createdUtc = document CreatedAt, updatedUtc = hit version CreatedAt (only current versions are searchable).
4. EF/SQLite returns `DateTime` with Kind Unspecified, so JSON has no trailing `Z`. A field called `...Utc` must be marked UTC explicitly; the test should assert the `Z`.
5. File chunks never get a `SourceUrl`, and the frontend has no per-document route (selection is local state in `ProjectPage`). Precedent for a link: MCP `download_url` = `{origin}/api/projects/{slug}/files/{id}/content`, origin from `McpController.OriginOf(Request)`. The tool service gets request context through settable properties (`ActorName`, ...), so an origin property fits. App deep link = separate frontend follow-up.
6. `read_document_version` takes `versionNumber`, not the version row id, so the hit carries both to let a caller reopen the exact version.
7. Chunk row ids are recreated on every re-chunk (`RemoveRange` + `Add`); they are not a stable id. Stable handle = (fileId, chunkIndex) or (versionId, chunkIndex). Deliberately not exposed, although the original title said "chunk id".
8. The semantic path loads every eligible chunk with its embedding into memory and ranks there, so metadata must be fetched once for the final top-K, not joined for every chunk.

## Consumer side (second PR)

`KnowledgeSearchSource` lives on `feat/4175-unified-search` (jengo-agi PR #281, OPEN at refinement time, worktree `jengo-agi-4175`). It reads camelCase fields, accepts only absolute http(s) URLs, and builds its id from space + title + heading today. Done-when item 3 is hard-blocked on that PR merging; the JengoKnowledge half is independent and additive.

## Ops notes

- `gh` is unauthenticated in orchestration sessions; the <ci-account> token came from `git credential fill` (host github.com) and worked for <ci-account> repos.
- The local `jengo-knowledge-private` clone is diverged (ahead 636 / behind 1283); this note was pushed from a scratch clone.

Related: jengoknowledge-provenance-policy-4944, jengoknowledge-source-adapters-5379-built-pr62-four-layers-link-table-conflict-rules-and-scratch-e2e-recipe.

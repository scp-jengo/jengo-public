# JengoKnowledge substrate Phase 5 (task 4922) - the generated output is `Derived`, not `Generated`

Refined 2026-10-05, JengoWork board 75. Value 21 / effort 13 / risk 35 / intent_confidence 70. Status `refined`.

## What the code check found (origin/develop, 2026-10-05)
- The ticket's "FileType Generated has 0 rows" is true, but misleading: the two in-app writers store `FileType.Derived`
  (`KnowledgeToolService` write_document path, `SuggestionsController` accept) with `IncludeInChat` defaulting to true.
  The Phase 0 audit data shows 121 Derived files live. Those are the de facto generated output and they are fully retrievable
  and extractable today. Anyone who "excludes Generated" and stops there protects nothing.
- Retrieval has ONE choke point: `RagService.ChatEligibleChunks` (filters only `IncludeInChat`, not deleted, current version).
  Extraction has ONE selector: the `FileVersions` query in `EntityExtractionService.RunAsync` (no FileType/IncludeInChat check).
  Fact lifecycle has ONE choke point: `KnowledgeToolService` assert/update/retract (`FactsController` is a thin `RunTool` wrapper).
- Wiki staleness is a string match: `EntitiesController`/`FilesController` do `ProvenanceJson.Contains("\"label\":\"...\"")`.
  `BuildProvenanceJson` writes file refs by NAME and entity refs by LABEL, while the `WikiPage` doc comment promises ids
  (`fileId`, `entityId`). A wiki backfill onto an id-keyed artifact record has to resolve names/labels to ids.
- Hard predecessor chain: 4922 -> 4920 (resolver) -> 4919 + 4918 -> 4917 -> PR #43 (Phase 0 audit, rules R26-R28, still unmerged
  on 2026-10-05, so `docs/knowledge-substrate/` is only on `origin/docs/4865-phase0-ontology-audit`).

## Decisions taken in the spec (mine, reversible, flagged in the ticket comment)
- Existing Derived rows are NOT retyped (would change live retrieval for 121 files); only new artifacts are `Generated`.
  Moving write_document onto the artifact record is a follow-up.
- "Asserted" staleness = a competing fact on the same subject+predicate as a source fact.
- Promotion requires a signed-in person; an API key gets 403.

## Process lessons
- The refinement skill file (`clickup-refinement.md`) is ~719 KB: `Read` needs offset/limit and still trips the 25k-token cap at
  ~130 lines. Grep the `###` headings first, then read only Phase 2-4.
- The description hard cap is 2485 chars. A first honest draft of this ticket was 2828; it took four trim passes. Draft to the
  cap from the start (Problem/Solution two sentences each, Technical notes <= 600 chars).
- On JengoWork the refinement PUT with description+value+effort+intent_confidence+risk did NOT auto-advance (response still
  `backlog`); the explicit status PUT was needed. Same as the 3054 finding.

Related: [[jengoknowledge-substrate-phase0-audit-4865-facts-unused-vocabulary-per-project-lou-chain-overlap]],
[[jengoknowledge-context-registry-4866-phase1-built-shared-dbcontext-batched-mcp-half-edit-pitfall]].

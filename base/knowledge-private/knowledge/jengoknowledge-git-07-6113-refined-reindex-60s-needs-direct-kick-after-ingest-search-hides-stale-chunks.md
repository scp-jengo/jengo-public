---
title: JengoKnowledge GIT-07 (task 6113, re-chunk after every commit) - refined; the 60 s goal cannot be met by the existing 60 s backfill loop, search already hides stale versions, polling dies with the idle IIS pool
source: JengoWork task 6113 (board 75), refinement session 2026-10-20, read against origin/develop of <github-org>/jengo-knowledge; siblings 6104 (GIT-01) and 6105 (GIT-02) already refined
type: project
date_integrated: 2026-10-20
tags: [jengoknowledge, board-75, task-6113, git-series, rag, chunking, backfill, webhook, refinement]
relevance_to_jengo: whoever builds 6113 after GIT-01/GIT-02 merge; also GIT-08 (6114, graph live updates) which should consume the same "indexed" event
---

# Core claim

6113 refined to `refined` (value 13, effort 13, urgency 3, risk 45, intent_confidence 62, comment 30702). Hard predecessors GIT-01 (6104, linked repo + provider) and GIT-02 (6105, write-back returns commit SHA + path "for GIT-07 to re-index") are sequencing, not a the owner decision. Four code facts shaped the spec; a builder who only reads the ticket will miss them.

# What the code does today (origin/develop)

1. **Chunking is a polling loop, not an event.** `EmbeddingBackfillService` wakes every 60 s (15 s start delay), picks CURRENT file versions that have no `FileChunks` yet (oldest first, 20 per cycle) and calls `RagService.CreateChunksForVersionAsync`. A new version from a git push, UI save or write-back is therefore searchable after "next tick + extraction + embedding time", i.e. the ticket's "within 60 seconds" is NOT guaranteed by the loop alone. The spec requires a direct kick (wake the loop or call the chunker inline) right after the index run creates the version.
2. **Search already hides stale content.** `RagService.RetrieveAsync` only returns chunks whose version is the file's `CurrentVersionId`, whose `FileRecord` is not `IsDeleted` and has `IncludeInChat`. So a deleted/renamed/superseded file disappears from answers as soon as the record changes. What is NOT cleaned up: the old versions' `FileChunks` rows stay in the table (only `CreateChunksForVersionAsync` removes rows of the SAME version before re-creating). The ticket's "chunk invalidation of deleted/renamed files" is therefore about row cleanup and the "no hits" guarantee, not about making search correct.
3. **Git push ingest is the existing repo-to-database path** (`GitPushIngestService.IngestAsync`: new `FileVersion` via `FileStorageService`, soft delete for removed files, provenance Channel=git + commit). It serves the Space's OWN mirror (`files/` only, no subdirectories); a linked external repo has directories, `FileRecord` has `FolderId` and a 500-char `Name`, so the path mapping is an implementer decision. Reuse the version path, not `GitMirrorService` (opposite direction: serves a Space AS a remote).
4. **The live IIS pool sleeps.** Pool `jengo-knowledge` is OnDemand with a 20 min idle timeout (finding from task 5394); every hosted service stops with it. A GitHub webhook request starts the pool, a polling timer does not. A local-folder link (polling only) cannot promise 60 s on a quiet site unless the pool is set to AlwaysRunning, which is a host change for the owner. Not a build blocker; recorded in the spec and the comment.

# Decisions taken while refining (reversible)

- Trigger = GitHub webhook (HMAC signature, secret referenced by credential name via `ICredentialResolver`) as primary, 30 s polling as fallback and for local folders. The ticket said "webhook OR polling"; GitLab waits for a provider (GIT-01 scopes GitHub + local only).
- Idempotency keyed by commit SHA, and "same content = no new version" so a write-back commit (GIT-02) that the UI already stored does not create a duplicate version or loop.
- Status indicator = last indexed time + running + failed-with-last-good-time; "updated" must never show before the chunks exist.
- Open assumption shared with 6104/6105 and still unconfirmed: the linked repo is the source of truth. If the owner decides database-first for linked projects, the diff base and the content source change; the 60 s kick, stale-chunk cleanup and status stay.

# Addendum: who owns the first import (found after refining, comment 30707)

A sibling session refined GIT-11 (6118, several repos per project) minutes earlier and put the INITIAL import plus a "Sync now" button in its own scope, leaving commit-triggered refresh to 6113. The original 6113 spec never said what the diff base is when no commit has been indexed yet. Resolution (additive comment, not a description PUT, because the task was already at `refined`): 6113 owns ONE routine "index the changes from commit A to commit B" plus the stored last-indexed commit per link; with nothing stored it indexes the whole tree once; 6118's first import and "Sync now" call the same routine. Lesson: when refining a ticket in a numbered series, grep the sibling tickets refined the same day for words like "import", "sync", "first" before closing, not only the ones named as predecessors.

# How to verify when building

`dotnet test` with a temp local git repo (2 files: change one, delete, rename, same SHA twice, bad signature, forced failure), then an e2e script modelled on `tests/e2e_git_push.py` that polls the search endpoint and asserts a hit within 60 s. Skip switched-off spaces in the query (`ServiceEntitlementGate.DisabledProjectIdsAsync`), as the backfill does.

# Connections
- [[jengoknowledge-git-series-6104-refined-gap-db-first-vs-repo-first-credential-by-name]] (series overview; memory note)
- [[jengoknowledge-source-adapters-5394-refined-scheduled-refresh-and-providers-seam-absent-app-pool-sleeps-entitlement-gate]] (the idle-pool and entitlement-gate findings reused here)
- [[jengoknowledge-source-adapters-5379-built-pr62-four-layers-link-table-conflict-rules-and-scratch-e2e-recipe]] (credentials by name, scratch-instance recipe)

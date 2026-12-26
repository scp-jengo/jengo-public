# JengoKnowledge GIT-11 (6118): multi-repo support refined - everything keys on ProjectId, nobody owns the first import

Task 6118 (board 75, JengoKnowledge) refined 2026-10-20, comment 30700, status `refined`, V8/E13/U3/R30/IC62. Part of the GIT-01..12 series; companion to the 6104 baseline (database-first, generated git mirror, credential by name) and the 6106 editor baseline.

## What the code says (<github-org>/jengo-knowledge, origin/develop)

- `RagService`, `GraphService` and `ProjectAccessService` all filter on `ProjectId`. A project is therefore the unit of search, graph and access. "RAG and the knowledge graph span all linked repos" needs no change to those services IF every repo's files live in the same project.
- `FolderNode` has a materialised `Path` and `FileRecord.FolderId`, so "one top-level folder per repo" fits the existing model. The Files tab is flat and the folders API has no UI today; the full tree/timeline views belong to GIT-09 (6115).
- `MemberScope` is Read < Write < Admin < Owner, per project. A per-repo permission is cheapest as an access flag on the link (readonly | readwrite, precedent: `DataSource.Access`) capped by the caller's project scope, not a second member list.
- No linked-repo code exists on develop yet (grep for RepoLink/IGitProvider/GitProvider is empty): GIT-01 (6104) is refined but unbuilt, and its spec is ONE link per project. GIT-11 is a hard predecessor chain on it, not a `needs input`.
- The generated git mirror and push-ingest accept only flat `files/`; linked-repo documents must stay out of the mirror or they loop.

## The gap worth remembering

GIT-01 only lists and reads a linked repo through a provider. GIT-02 is write-back, GIT-07 (6113) re-chunks after a commit. Nothing in the series owns the FIRST import of a linked repo's files into the project, yet "RAG searches both repos" is impossible without it. 6118 puts an initial import plus a "Sync now" button in scope and leaves commit-triggered refresh to GIT-07. If 6105/6113 decide repo-first, that import may move.

## How to apply

For 6114 (live graph updates), 6115 (visualisations), 6117 (AI navigation) and 6120 (a third party onboarding, "link the jengo-a third party repo"): check whether the link table is 1:N before assuming a single repo, and ask who imports the files before promising search/graph coverage. Read code with `git show origin/develop:<path>`; the base checkout `<jengo-root>-knowledge` is on a stale reconcile branch.

Related: jengoknowledge-git-series-6104 baseline (memory note), jengoknowledge-6106 editor baseline.

---
title: JengoKnowledge Git-parity versioning (task 4009, PR #64) - one version store, drafts in their own tables, git replay with cutover
source: JengoWork task 4009, <github-org>/jengo-knowledge PR #64 (develop), review session 2026-10-13
type: tool
date_integrated: 2026-10-13
tags: [jengoknowledge, versioning, git, drafts, branches, rollback, 4009, 4116, 4125, 4944]
relevance_to_jengo: JengoKnowledge is meant to replace private GitHub repos as the knowledge store for Jengo Cloud Workspace instances; this is the history/branch/diff/rollback layer and its git mapping.
---

# JengoKnowledge Git-parity versioning (4009)

## Core claims

1. **One version store.** `DocumentVersioningService` (history, read-any-version, diff, rollback, draft branches, sync, publish) is the only place that knows how versions work. `VersionsController` (REST), `KnowledgeToolService` (MCP + chat agent), the web UI and the git mirror all call it. 4125's list/read/diff/rollback tools and 4944's per-version provenance already existed on develop; 4009 built the missing layers on top, not beside them.
2. **Drafts live in their own tables** (`DocumentBranches`, `DocumentBranchVersions`), never in `FileVersions`. Every existing reader assumes "highest version number = the document"; a draft stored there would leak into search, embeddings, exports and git `main`. Publishing is the only way a draft becomes a `FileVersion`.
3. **Rollback = a new top version** (`RestoredFromVersion` set), never a rewrite; `expectedVersion` is mandatory so a concurrent edit is refused (`409 version_conflict`), chunks/embeddings of the target are copied so search works at once.
4. **Publish semantics:** fast-forward when the published text did not move, three-way merge (`TextMerge`) when it did, `409 merge_conflict` with regions + marker text otherwise; `strategy=overwrite` is explicit and one rollback away. Space branch = same name across documents, all-or-nothing. Draft writes conflict on `expectedHead` / the unique `(BranchId, Seq)` index (`branch_head_conflict`). Saving a draft is exempt from the commit-message policy (4944); publishing is not.
5. **Version <-> git mapping (what #4116 asks for):** published version = commit on `refs/heads/main`, draft version = commit on read-only `refs/heads/drafts/<branch>`, publish = merge commit (second parent = draft head), rollback = commit, push = the pushed commit itself (stored on the version, no second commit). Version -> commit via `GitCommit` on the rows; commit -> version via `Knowledge-*` trailers. Authors are pseudonymous (`user-<id>@knowledge.invalid`), because anyone who may clone sees the log.
6. **Additive only:** `VersioningSchema.Ensure` (2 tables + 4 nullable `FileVersions` columns, idempotent; `EnsureCreated` builds the same shape on fresh DBs).

## Traps worth remembering

- **Cutover:** `VersionCommitReplayer` appends one `git fast-import` run on top of what the mirror holds. A mirror that existed before the feature keeps its snapshot history; versions up to the first sync with the new code stay `gitCommit = null` (a marker file records the cutover). Brand-new/wiped mirrors replay from v1. Nobody should promise "git log shows every historical version" for old projects.
- `fast-import` does NOT continue from the tip of a ref that merely exists in the repository: the first commit of each ref in a stream must say `from <tip>` (or `from refs/heads/main` for a new draft ref), else it writes a parentless commit and refuses to move the ref.
- A push must not move or create `refs/heads/drafts/*`: `EnforceMainOnlyAsync` snapshots the mirror's own draft refs before receive-pack and restores them after (and the pre-receive hook rejects the push with a readable message).
- Published drafts have no chunks until the existing `EmbeddingBackfillService` picks them up (same as any new version); rollback copies chunks instead.
- Board 75 (JengoKnowledge) only allows `todo -> busy -> review`, and the move to review needs a comment posted AFTER the move to busy (see [[dead-session-adoption-orphan-servers-parent-pid-and-rejected-status-put-still-persists-score-4009]]).

## Verification recipe (throwaway instance, nothing touches production data)

`ConnectionStrings__Default`, `FileStorage__Root`, `GitMirror__Root`, `Urls` env vars on a scratch dir, `dotnet JengoKnowledge.API/bin/Debug/net10.0/JengoKnowledge.API.dll` (prints the ADMIN KEY once), then `tests/e2e_versioning_branches.py <url> <key>` (REST + real git over smart HTTP, 89 checks) and, with `VITE_PROXY_TARGET=<api url> node node_modules/vite/bin/vite.js --port N --strictPort` in `frontend/`, `tests/e2e_versioning_ui.py <api> <key> <ui> <shots>` (Playwright, 29 checks). 527/527 dotnet tests. Same recipe family as [[jengoknowledge-headless-verify-recipe-plus-urls-env-var-gotcha-4397]].

## Connections

- Builds on [[jengoknowledge-provenance-policy-4944]] (per-version author/channel/message, commit-message policy).
- Coordinates with 4125 (audit/diff/rollback on writes), 4005/4116 (git protocol layer); docs: `docs/versioning.md`, `docs/git-interface.md` in the repo.
- Source-adapter versioning for entities (not documents) is a separate mechanism: [[jengoknowledge-source-adapters-5379-built-pr62-four-layers-link-table-conflict-rules-and-scratch-e2e-recipe]].

## Open at hand-over

Human review + merge of PR #64; nothing deployed. The first mirror sync after a deploy has not been timed on a large real space; the History UI has had no human look yet.

# JengoKnowledge per-project provenance policy (task 4944) - refinement path map

Refined 2026-10-05 (JengoWork board 75, task 4944, value 21 / effort 13 / risk 30 / intent_confidence 74).
Spec lives on the task; this note is the implementer's inventory, verified against `origin/develop` of
`<github-org>/jengo-knowledge` (the local `<jengo-root>-knowledge` checkout was 7 commits behind).

## Core claim
A "require commit message" gate is vacuous unless it checks the CALLER's own message. Today every
agent-facing path substitutes a default before the version is written, so a naive
`string.IsNullOrWhiteSpace(commitMessage)` check inside `FileStorageService.UploadAsync` would never fire.

## Every place a knowledge version is created (origin/develop)
| Path | Where | Default text applied today |
|---|---|---|
| REST upload (web) | `FilesController.UploadFile` -> `FileStorageService.UploadAsync` | none (null) |
| MCP `write_document` | `KnowledgeToolService.WriteDocument` | "Written by knowledge agent" |
| MCP/chat `update_document` content | `KnowledgeToolService.UpdateDocument` -> `UploadAsync` | "Updated by knowledge agent" |
| `update_document` metadata-only | same method, builds its own `FileVersion` (carries content forward) | "Metadata update: ..." |
| `rollback_document` | `KnowledgeToolService.RollbackDocument`, own `FileVersion` | "Rollback to version N" |
| MCP `upload_file` / `ingest_from_mail` | `McpController.StoreBytesAsync` | none |
| Chat suggestion accept | `SuggestionsController` (~L72) | "Accepted from chat suggestion" |
| Visual asset upload / Design DNA save | `VisualAssetsController` (L110, DesignDna has its own CommitMessage) | "visual asset: <file>" |
| Git push | `GitPushIngestService` phase 2 (message from the git commit; empty -> "git push <sha>") | fallback text |
| `copy_document` | `FileStorageService.CopyFileToProjectAsync` | "Copied from [slug] file #N vN (sha256 ...)" |
| Website (re-)import | `WebsiteImportService` creates a new `WebsiteSource` Version, NOT a FileVersion; no message field at all | n/a |

Design consequence: `UploadAsync` callers must pass the raw caller message separately and apply the default
AFTER the policy check. Rollback and the metadata path build `FileVersion` rows themselves, so they each need the
same shared gate call. Git push must evaluate the gate in phase 1 (validation) - phase 2 applies with
compensation and a mid-push rejection would half-apply.

## Gotchas found
- `FileVersion.AuthorKeyId` is a mixed namespace: `FilesController.UploadFile` stores
  `ApiKey?.Id ?? CurrentUser?.Id ?? 0`, so a logged-in web user's USER id lands in a column named for API KEYS
  (and 0 when neither). Legacy rows cannot be attributed reliably; do not backfill. New columns needed:
  author user id, channel, optional source ref (all nullable, additive).
- REST upload/patch/delete write no `KnowledgeAudit` row (only `copy_document` does); MCP mutations audit via
  `McpController.Audit` (best-effort, own DbContext). The version row itself is the audit trail for document
  changes (`KnowledgeAudit` doc comment says so); policy changes fit `KnowledgeAudit` exactly (`BeforeJson`
  = old value, `ArgsJson` = new, `Channel` = rest).
- Metadata-only updates ALSO create a `FileVersion` here (so the concurrency token moves), with an auto message.
  "Exempt from the policy" therefore means exempt from the requirement, not "creates no version".
- The web viewer hardcodes `commitMessage = 'Edited in viewer'` (`ProjectPage.tsx` ~L196) and the upload dialog
  labels the field "Commit Message (optional)" (~L740). The server can only enforce non-blank; the UI must stop
  sending the constant when the policy is on.
- `FilesController.UploadFile` maps `InvalidOperationException` to 409 Conflict. A policy rejection must be a
  distinct 422, never the version-conflict 409 (and a stale `expectedVersion` must still win as the existing conflict).
- No project settings page, no REST rollback and no history UI exist; `ProjectsController` is read-only. Project
  edits happen only via MCP `update_project` (Admin scope). 4570 builds the history UI; 4009 also extends versions.
- Schema: no EF migrations. `EnsureCreated()` + guarded `ALTER TABLE ... ADD COLUMN` list in `Program.cs`
  (~L221). New columns: `Projects.RequireCommitMessage INTEGER NOT NULL DEFAULT 0` etc.

## Decisions I made while refining (reversible, listed on the task comment)
Every version counts incl. a document's first; metadata-only edits and copy exempt; toggle via web/REST only (an
Admin-scope MCP agent must not be able to switch the policy off); "require source ref" toggle deferred, optional
`sourceRef` stored per version.

## Ops note
PR creation for this repo works with the <ci-account> PAT in vault (`gh api` shows push=true). The `gh auth token`
values on the box are junk (len 7), and task 4570's "PAT 401 / vault credential" blocker is outdated.

## Connections
4125 (audit/diff/rollback, done), 4123 (expectedVersion), 4570 (history UI, blocked), 4009 (git-parity versioning,
busy), 4005/4116 (git interface). See also `jengoknowledge-4864-deploy-version-branch-pr45-urls-env-var-for-published-dll-plus-sdk-autostamp-unknown-test.md`
for the same repo's branch/PR conventions.

## Outcome (implementation, 2026-10-05) - PR #48, task in review, implementation_confidence 80

Shipped as designed above. What a later session on this repo needs to know:

- **The gate**: `ProvenancePolicy.EnforceAsync` (Services/ProvenancePolicy.cs). `FileStorageService.UploadAsync`
  now takes a `VersionProvenance` (channel, author key, author user, CallerMessage, DefaultMessage, SourceRef,
  PolicyExempt) instead of a pre-defaulted string. Rollback calls the gate itself, git push calls it in the
  pre-receive hook and again in phase 1. Only four places insert a `FileVersion` (upload, copy, metadata-only,
  rollback); `grep "FileVersions.Add"` should keep returning exactly those.
- **Sibling PRs keep adding version-writing paths.** Marketing Machine (PR #49/#50/#52) added "confirm block text"
  and generated drafts while this PR was open; each landed as a merge conflict or a compile break. Any new
  `UploadAsync` caller must pass a `VersionProvenance` and decide: gated (pass the caller's raw message) or
  `PolicyExempt = true` (system output only, never a caller's own change). Generated Brand Strategy drafts are
  exempt; confirm is gated. After every develop merge, grep tests for old-signature `UploadAsync(..., "msg", null)`
  calls: PR #50's new test broke the build that way and only a real build caught it.
- **Frontend**: one shared hook `useRequireCommitMessage` (src/useRequireCommitMessage.ts). The Brand block page has
  three "Bevestig deze tekst" buttons sharing one reason field; they go through one `confirmText()` that focuses it.
- **e2e suites false-fail on a used instance.** e2e_mcp (11 fails) and e2e_versioning (2 fails + traceback) pass 45/65
  on a FRESH instance and fail when run after other suites on the same one. Use a fresh instance per suite
  (the runner `C:\temp\run_e2e_fresh_4944.ps1` does that); do not read those failures as regressions.
- **Adopting a dead session's worktree**: its throwaway API server was still running and held the
  worktree's `bin\...\JengoKnowledge.API.dll`, so `dotnet build` failed with MSB3027 while
  `dotnet build | tail && dotnet test --no-build` still reported 148 passing (the pipe to `tail` hides the exit code,
  and the test run used stale binaries). Check the build output for "Build succeeded" and look for a leftover
  `dotnet` whose command line points into the worktree before trusting any pass count.
- **JengoWork lane rules seen here**: `todo` -> `review` is a 403 "transition not allowed"; go `todo` -> `busy` first,
  and `review` then needs a comment posted AFTER the busy move (422 gate=comment). The API also 429s under load:
  retry with backoff inside a script, not a shell sleep.
- Not done / left: no REST rollback or history UI (task 4570), 4009 also extends versions (the new columns are
  additive), website re-import has no commit message so it is not gated, nothing deployed.

## Review outcome (2026-10-05, review session) - PR #48 MERGED (aea73eb on develop), task in testing

Approved with no changes. Independent evidence: build clean (0 warnings), 151/151 unit tests, provenance e2e 89/89,
regression suites on fresh instances (versioning 65, mcp 45, git_push 42, copy_document 33), real Chromium check 20/20,
and the PR build booted on a snapshot of the live db (95 projects / 679 versions): 4 additive columns, zero rows
changed, every project stays off. Scores: review_confidence 82, test_confidence 80.

Still open (all for the owner, none a defect): confirm the three reversible calls (generated Brand Strategy drafts exempt;
toggle web/REST only, no MCP tool; no separate "require source" toggle), decide on gating website re-import (it has no
commit message field), give the deploy go (nothing deployed; deploy.py is a human-approved step). Cosmetic: the policy-change
audit row says channel "rest" even when the web UI toggled it. 4570 renders the history UI.
Review recipe + traps (live-db snapshot self-heal check, e2e defaults point at the live instance, git e2e hangs from the
PowerShell tool): `jengoknowledge-review-4944-live-db-snapshot-selfheal-check-plus-e2e-live-port-and-git-e2e-from-bash-traps.md`.

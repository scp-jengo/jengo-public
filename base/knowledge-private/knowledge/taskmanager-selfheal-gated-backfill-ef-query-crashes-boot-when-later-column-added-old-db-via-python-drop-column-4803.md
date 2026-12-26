---
title: TaskManager self-heal - an EF query inside a "column newly added" backfill crashes the boot on old databases when a LATER column is added to the same entity; build the old-schema DB with python sqlite3 DROP COLUMN
source: JengoWork task 4803 review (<github-org>/taskmanager PR #262, fix commit f5e9ad6, squash f980683)
type: pattern
date_integrated: 2026-10-13
tags: [taskmanager, sqlite, self-heal, ef-core, review, startup-crash, old-schema, verification]
relevance_to_jengo: The TaskManager self-heal block has a second ordering trap besides "EF query before the ALTER": a backfill that only runs when an OLD column was just added still issues an EF query, and EF selects EVERY mapped column. Any PR that adds a column to that entity later must put its ALTER above that backfill. Also gives a 5-minute recipe to prove it on a genuine old-schema DB without checking out an old commit.
---

# The trap

`TaskManager.Api/Program.cs` self-heals the live SQLite DB with raw `ALTER TABLE ... ADD COLUMN` right after `EnsureCreated()`
(no EF migrations). Some blocks are gated on "column newly added" and then run an EF LINQ query to backfill, e.g. task 3495:

```csharp
var versionNumberColumnAdded = TryExec("ALTER TABLE Attachments ADD COLUMN VersionNumber ...");
if (versionNumberColumnAdded) { var groups = db.Attachments.OrderBy(...).ToList()...; db.SaveChanges(); }
```

That `db.Attachments...ToList()` selects every column the CURRENT model maps on `Attachment`. PR #262 added `Attachment.Sha256` and put
its `ALTER TABLE Attachments ADD COLUMN Sha256` ~20 lines BELOW that block. Result on a database that predates attachment versioning
(no VersionNumber, no Sha256): the gated block runs and the boot dies with
`SqliteException: SQLite Error 1: 'no such column: a.Sha256'` at the `ToList()`.

Why every check missed it: all tests build a FRESH `EnsureCreated()` database (already the final schema), and live already has
`VersionNumber`, so `versionNumberColumnAdded` is false there and the block never runs. Only an old/restored copy hits it.
Rule: a gated backfill is an EF query too - when a PR adds a column to an entity, grep the self-heal block for EVERY `db.<Entity>`
LINQ call (gated or not) and put the new ALTER above the first one. (The earlier incidents: 1434 `b.TenantId`, 5275 WorkItems query -
same family, different trigger.)

# Prove it in ~5 minutes (no old commit needed)

1. Build the PR head. Boot it once on a scratch DB (PowerShell `Start-Process -PassThru`, record the PID, kill only that PID):
   `ConnectionStrings__Default=Data Source=<dir>\fresh.db`, `ASPNETCORE_URLS=http://<ip-address>:<port>`, `ASPNETCORE_ENVIRONMENT=Production`,
   working dir = the `TaskManager.Api` folder, `dotnet bin\Debug\net10.0\TaskManager.Api.dll`. A 401 from `/api/auth/me` = it is up.
2. Turn the fresh DB into an old one with python (sqlite 3.35+ supports `DROP COLUMN`; Python 3.12 here bundles 3.49):
   `PRAGMA wal_checkpoint(TRUNCATE)` first (the killed process leaves a -wal), copy the file, `PRAGMA journal_mode=DELETE`, then
   `DROP INDEX` for any index that references the column, `ALTER TABLE <t> DROP COLUMN <c>` for each new column, `DROP TABLE` for new tables.
   Copy the result twice (pre-fix, post-fix).
3. Boot the pre-fix build on copy 1: expect the crash (exit code non-zero, stderr `no such column`, stack points at the `ToList()` line).
   Apply the fix, rebuild, boot on copy 2: stays up, and `pragma table_info` shows the healed columns + new tables/indexes.

Verified this way on PR #262: pre-fix `no such column: a.Sha256` at Program.cs:973; post-fix boot clean, `Attachments` gained `Sha256`+`VersionNumber`,
`AttachmentUploads` + 3 indexes created. Fix = move `TryExec("ALTER TABLE Attachments ADD COLUMN Sha256 TEXT NULL")` above `var versionNumberColumnAdded`.

# Small facts from the same review (so nobody re-derives them)
- Dev-mode scratch API: `ASPNETCORE_ENVIRONMENT=Development` auto-uses `Auth:DevUser` from appsettings.Development.json, but you still need
  `curl -c jar /api/auth/login` once; the dev user is not an admin, so only a board-SCOPED agent key can be minted
  (`POST /api/apikeys {"name":..,"asAgent":true,"scopeBoardId":1,"scopeLevel":"full"}`; anything else is an empty-body 403). Route is `/api/apikeys`, not `/api/keys`.
- Live `Request.Scheme`: the ClickUp-v2 task `url` field is built as `{Request.Scheme}://{Request.Host}` and the live API returns `<internal-url>`,
  so for a caller that comes in via the public hostname the app sees https. (`LinkPreviewHtml.BaseUrl`'s comment claims the app sees plain http behind the proxy -
  that is not what the live task `url` shows; treat the comment as unverified.)
- A review -> testing move on board 3 first needs the agent's OWN comment (422 `{"gate":"comment"}`); the score fields in the same PUT still land and are echoed, so
  after a 422 post the comment and resend only `{"status":"testing"}`.
- `gh` keyring tokens for <ci-account> are dead on this host; `git credential fill` (protocol=https host=github.com path=<github-org>/<repo>.git) yields a working token.
  Push with `git -c credential.helper= push https://x-access-token:$[email removed]/...` and keep the token in a file, never in output.

Related: [[taskmanager-binary-attachment-upload-ticket-4803-pr262-local-e2e-with-live-fixtures-chatgpt-egress-unverified]],
[[taskmanager-selfheal-ordering-incident-1434]], [[headless-verify-handwritten-schema-selfheal-via-old-branch-worktree-646]].

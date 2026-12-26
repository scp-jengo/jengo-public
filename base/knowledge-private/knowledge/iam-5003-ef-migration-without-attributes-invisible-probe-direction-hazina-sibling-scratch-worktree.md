# IAM 5003: a hand-written EF migration with no [Migration] attribute is invisible, and a probe scaffolds the opposite direction from the ticket

Task 5003 (IAM board 44, refined 2026-10-05): `IdentityProviders.AllowedRedirectUris` said jsonb in the snapshot and the C# migration but text in the model, the manual SQL and the live database.

## Core claims (each verified live this session, not read from the ticket)

1. **A migration `.cs` with no `[DbContext(typeof(...))]` + `[Migration("<id>")]` and no `.Designer.cs` is not discovered by EF at all.** `dotnet ef migrations list --no-connect` omitted `20260926120000_AddAllowedRedirectUrisToIdentityProvider` while listing the two newer hand-written migrations (`20261002120000_AddApprovalVotes`, `20261005120000_AddPrincipalKindAndManager`), which carry the attributes inline. Editing the invisible file's `type:` is documentation only. Sweep for the class with: for each `Migrations/<id>_*.cs` check the file or its Designer for `[Migration(`.
2. **The probe's scaffolded direction is the thing to read, not the ticket's prediction.** The ticket predicted `AlterColumn text -> jsonb`; `migrations add Probe` produced `AlterColumn ... type: "text", oldType: "jsonb"` (jsonb -> text), exactly one operation, so this column was the only real drift on develop at 74f8578.
3. **Probe side effects hide the real delta.** On Windows the tool rewrites the LF snapshot with CRLF (13k-line diff) and bumps `ProductVersion` (10.0.10 -> 10.0.12). `git diff --ignore-cr-at-eol` shows the true change (1 type line + the version). Hand-edit the one snapshot line instead of committing the regenerated file.
4. **Live schema is not migration-managed.** Live `__EFMigrationsHistory` holds 3 rows; the app only calls `EnsureCreatedAsync` (DatabaseSeeder) and schema changes ship as `docs/manual-migrations/*.sql`. So never `database update` against live, and registering a migration in the chain has no live consequence.

## Headless probe recipe (no database needed)

- `ConnectionStrings__DefaultConnection=<any dummy>` and `dotnet ef migrations add Probe --project src/IAM.Infrastructure --startup-project src/IAM.API`; `migrations list --no-connect` for discovery. dotnet-ef 10.0.9 is installed.
- A scratch **detached worktree** of iam-system needs the sibling Hazina checkout: `Directory.Build.props` defaults `HazinaRoot` to `..\hazina\`. `dotnet restore` only prints "Skipping project ... because it was not found" and the failure surfaces later. Put a detached `git worktree add <parent>\hazina HEAD --detach` beside it (or set `HAZINA_ROOT`), never write build output into the shared `C:\projects\hazina`. Remove both worktrees afterwards.
- Read-only live check: read the service config and use `psql`. Set the password env var for the call only and clear it afterwards (a `Remove-Item Env:...` line was rejected by the PowerShell tool's path guard before anything ran). Never print the connection string.

## Spec-writing note

The first description draft was 2551 chars against the 2485 cap; the payload builder's `assert len<=2485` stopped it before any PUT. Keep the length assert in the build step.

## Connections

- `iam-5000-deploy-develop-head-refinement-live-recon-invite-role-rule-schema-diff.md` (same deploy that exposed the column drift)
- `a client-platform-ef-migration-chain-broken-verify-via-scoped-script.md` (same "Designer-less migration is silently excluded" class, different repo)
- `ef-core-ensurecreated-hastables-skip-race-sqlite-alter-before-create.md` (EnsureCreated is a no-op on an existing DB, hence manual SQL)

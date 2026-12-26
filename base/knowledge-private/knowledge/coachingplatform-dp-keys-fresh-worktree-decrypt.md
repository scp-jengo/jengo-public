# A committed DataProtection key ring + encrypted dev DB breaks decrypt on any new worktree/machine

**Source:** task 920 (JengoWork board 8, Coach OS), PR #24

## The problem

Multiple prior sessions on this repo (see AGENT_PROGRESS.md entries from tasks 869eej1z6,
869e7ngbn and others) independently hit `System.Security.Cryptography.CryptographicException:
The payload was invalid` when calling `GET /api/deelnemers` (or anything else that decrypts a
`DossierRegel.WaardeVersleuteld` field) against a freshly checked-out worktree, and every one of
them logged it as "pre-existing, unrelated environment problem" without ever finding the root
cause — they just worked around it (refreshed local data, or skipped verification of that one
endpoint) and moved on.

## Root cause

`data/dp-keys/*.xml` (the ASP.NET Core DataProtection key ring) and `data/tenants/*/coach.db*`
are **committed to git** in this repo, despite `.gitignore` explicitly listing `data/*.db`,
`data/*.db-shm`, `data/*.db-wal` — meaning someone force-added them at some point (`git add -f`)
and they've stayed tracked ever since. Every `git worktree add` from `origin/main` therefore
checks out:

- a DataProtection key XML file that was DPAPI-protected (`Microsoft.AspNetCore.DataProtection`
  defaults to protecting the key-encryption-key with Windows DPAPI, user- or machine-scoped) by
  whoever's Windows account originally generated it, and
- a `coach.db` whose `DossierRegel.WaardeVersleuteld` values were encrypted using that same key.

On any machine/user account that isn't the exact one that generated the key, DPAPI cannot
unprotect it, so `IDataProtector.Unprotect(...)` throws immediately on any encrypted dossier
field — even though the app itself starts up fine, `dotnet build` is clean, and every endpoint
that doesn't touch encrypted data works perfectly.

## Fix (for verification purposes, not applied to the repo in task 920 — out of scope)

Before running `dotnet run` in a **new** worktree for local verification:

```bash
rm -f data/dp-keys/*.xml
rm -f data/tenants/*/coach.db data/tenants/*/coach.db-shm data/tenants/*/coach.db-wal
rm -f data/tenants/*/instellingen.json   # also seed-time-generated, also git-tracked in some tenants
```

Then `dotnet run` regenerates a fresh, locally-valid key and reseeds the DB from scratch
(`Program.cs` calls `Seed.Vul(...)` etc. on `EnsureCreated()`). Remember to `git checkout --
data/` (restore the committed files) and delete any newly-created untracked tenant DB/key files
before committing — don't ship worktree-local test data.

## Real fix (recommend as a follow-up ClickUp task, not done here)

Add `data/dp-keys/` and `data/tenants/*/coach.db*` to `.gitignore` for real (force-remove from
git tracking with `git rm --cached`), and instead commit a `data/tenants/.gitkeep` or a seed-only
bootstrap so a fresh clone/worktree just reseeds locally. This is a repo-hygiene fix independent
of any single task and low-risk (the checked-in files are dev/demo artifacts, not deploy
config) — but touches committed "production-looking" demo data, so it deserves its own reviewed
PR rather than folding it into an unrelated feature PR.

## Why this matters generically

**Any repo** that persists DataProtection keys to `PersistKeysToFileSystem(...)` and commits that
directory (accidentally or via `git add -f`) will show this exact symptom on every fresh
worktree/clone on a different machine or account. If a future session hits
`CryptographicException: The payload was invalid` immediately after `git worktree add`, check
`git ls-files <data-dir>` for a tracked key-ring or DB file before spending time on other
explanations.

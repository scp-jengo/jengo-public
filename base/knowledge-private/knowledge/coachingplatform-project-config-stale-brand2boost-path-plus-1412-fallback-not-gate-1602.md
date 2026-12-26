---
name: coachingplatform-project-config-stale-brand2boost-path-plus-1412-fallback-not-gate-1602
description: coachingplatform's known-project-config local path (C:\projects\brand2boost) is a stale empty scaffold; the real active checkout is C:\projects\coachingplatform. Also documents that task 1412's per-item translation feature only falls back, it never hides/gates content by language.
metadata:
  type: project
---

# coachingplatform local path is stale, and task 1412 is fallback-only (task 1602, 2026-09-06)

**Config drift found:** the auto-assembled KNOWN PROJECT CONTEXT block for Coach OS (and the
scratch file `C:\jengo\projects\coach_os_update.json`) both say `localFolderPath` /
`Local path` = `C:\projects\brand2boost`. That path is a stale empty `git init` scaffold (two
sub-`.git` repos, zero commits, zero source files - confirmed via a dispatched Explore agent that
burned a full cycle before reporting back "nothing here"). The real, actively-worked checkout is
`C:\projects\coachingplatform` (confirmed via dozens of worktree entries in
`jengo-registry-machine/worktrees.pool.md`, all named `coachingplatform-<task>`, and a live
`git log`/branch check there). **Before dispatching an Explore/investigation agent against this
project's "Local path", verify the path actually has source in it first** (a one-line `ls`), or
point the agent at `C:\projects\coachingplatform` directly instead of trusting the auto-assembled
context. Did not edit the scratch JSON file itself - unclear whether anything live reads it, and
fixing a database-backed `ProjectConfiguration` row (if that's the real source) is out of scope
for a refinement pass.

**Branch:** `develop` is the trunk (78 commits ahead of `main`, which is stale) - same pattern as
several other repos in this ecosystem (see [[iam-system-no-main-branch-develop-is-trunk]]). Use
`git show origin/develop:<path>` to read source directly without a local clone at all if the
clone location is in doubt - that's how this session did all of its investigation.

**Task 1412 ("Meertalig contentbeheer: taalvarianten per cursus/les/toets/content-item") shipped
FALLBACK, not GATING - don't assume "translatable" implies "hidden if untranslated".** It added
`VertalingenJson` to `Cursus`/`CursusLes`/`Toets`/`PersoonlijkeTekst` and a shared
`taalvariant(vertalingen, taal, veld, basis)` helper (`frontend/src/lib/types.ts`) - but that
helper's own contract is "return the translation if present, else always return the base text".
Every participant-facing list (`Cursussen.tsx` etc.) shows every item to every participant
regardless of language; there is no filter anywhere keyed on `Gebruiker.Taal` vs. an item's
`Taal`/`VertalingenJson`. A backlog ticket asking for "material only available to participants if
it's available in their language" is NOT satisfied by 1412 - it's a new gating feature built ON
TOP of 1412's translation fields. Confirmed no other content type (`KennisDocument`, `Pakket`,
`Groep`) has `VertalingenJson` at all, so those were explicitly scoped out of the gating task
rather than guessed into scope.

**Separately, the platform's own tenant-default language is still Dutch, not English**, despite
a `Cursus.Taal` default of `"en"` for new courses: `InstellingenData.Taal = "nl"`
(`backend/Coach.Api/Services/InstellingenService.cs`) and the `talen = d.Talen ?? ["nl"]`
fallback (`InstellingenEndpoints.cs`) both still default new tenants to Dutch. A backlog ticket
that says "English being the default language" is pointing at this specific default, not at
`Cursus.Taal` (already English) - split into its own small sibling task (1731) since it's an
unrelated, much smaller code path from the gating feature.

## Reuse
Any future coachingplatform i18n/multilingual ticket should: (1) verify the local path before
dispatching an Explore agent, or just `git show origin/develop:...` directly; (2) check whether
"translatable" already exists (task 1412's pattern) before re-speccing it, and separately whether
"gated/hidden by language" exists (it doesn't, as of this task) - these are two different features
that a vague backlog ask can conflate; (3) check `InstellingenData.Taal`'s literal default value
before assuming "default language" tickets are about course content rather than tenant setup.

## Connections
[[coachingplatform-content-language-vs-interface-language-1342]] (adjacent: course generation
language bugs, same `Taal`/`VertalingenJson` model). [[coachingplatform-taalswitcher-hidden-until-tenant-configures-2-plus-languages]]
(same "2+ languages" gating convention this task's spec reuses for scoping).

## Update 2026-09-07 — gating shipped (PR #63)

Built the gating feature this doc predicted was missing: `TaalToegangHulp.Beschikbaar()`
(`backend/Coach.Api/Services/TaalToegangHulp.cs`) is the one shared check — item's base `Taal`
(or the item's own `""`/null falls back to `InstellingenData.Taal`, the tenant default) matches
the participant's effective language, or a non-empty `VertalingenJson` entry exists for it; a
`MeertaligeTenant` no-op short-circuits everything true when `Talen.Count < 2`. An explicit
`alToegang` bool parameter (not a second code path) carries the "already enrolled/already
started" exception — callers pass `CursusInschrijving`/`ToetsAfname` existence straight in, which
keeps the whole function pure and DB-free, directly unit-testable (9 new tests, no EF/HTTP
fixture needed) the same way `ToetsEndpoints.BerekenResultaten` already was.

**Confirms this doc's scoping call was right:** `PersoonlijkeTekst` (content-items) has no own
`Taal` field at all (always falls back to tenant default) AND no participant-progress table
(no `CursusInschrijving`/`ToetsAfname`-equivalent) — so the "in-progress-retained" exception is
structurally moot for content-items, they just always re-evaluate. `KennisDocument`/`Pakket`/
`Groep` remain untouched, exactly as scoped out here.

**Wiring point count was bigger than the Problem/Solution prose implies:** "list/detail
endpoints" undersells it — reachable-by-id mutation endpoints that self-enroll on first call
(`POST .../start`, `POST .../toets/antwoorden`) needed the SAME gate inserted *before* their
existing "create enrollment if missing" branch, otherwise a direct POST bypasses the GET-level
404 entirely and silently self-enrolls into a non-matching-language item. Grep every endpoint
that already calls the existing `ToetsEndpoints.HeeftToegang`/`FilterOpToegang` (group-access)
helpers first — they mark every point that needs the parallel taal gate, since group access and
language access are gating the exact same discovery surface.

Live-verified against a real running instance rather than curl-guessing shapes — see
[[coachingplatform-tracked-seed-db-live-delete-verification-1413]] for the reusable recipe (manon
tenant, `data/tenants/*` git-tracked seed DB revert afterward); this task additionally used
`PUT /api/instellingen/teksten` with `{"talen":[...]}` to flip the tenant between single- and
multi-language live, which is the fastest way to exercise the noop branch for real instead of
just unit-testing it.

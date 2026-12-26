# Coach OS bundles (5829): two traps in the existing access code that a naive "bundle = GroepToegang row" build hits

Task 5829 (board 8, 2026-10-18), refined to `refined`, value 55 / effort 8 / urgency 34 / risk 45 / intent 78. No code written. Repo: <github-org>/coachingplatform, read from `origin/develop` (the local clone at C:\projects\coachingplatform was 134 commits behind `main`, never read the working tree).

## Trap 1 - "no rules = open" makes a bundled item public
`ToetsEndpoints.FilterOpToegang` / `HeeftToegang` treat an item with ZERO `GroepToegang` rows as open to every participant. A bundle grant is stored as `GroepToegang(SoortItem="bundel", ItemId=bundleId)`, so the bundled course itself still has no rule and stays visible to everyone. The ticket's Done-when ("non-member does not see it") only holds if resolution is: an item is restricted when it has direct rules OR sits in a bundle that has at least one grant; visible when a direct rule or a containing bundle's grant matches one of the user's groups. A bundle granted to nobody restricts nothing (consistent with the existing convention).

## Trap 2 - the group access PUT is replace-all
`PUT /api/groepen/{id}/toegang` runs `ExecuteDelete` on ALL of the group's `GroepToegang` rows, then re-adds only the lists in the body. `Groepen.tsx` (`slaGroepToegangOp`) sends just `trainingIds` + `toetsIds`. Result today: saving the access panel silently erases the group's cursus grants (no UI sets them, only the API does), and it would erase bundle grants the same way. Fix belongs in the bundle PR: a null list means "leave that kind alone", and the UI sends `bundelIds`.

## Other facts worth keeping
- Tenant DBs are per-tenant SQLite; new tables need `CREATE TABLE IF NOT EXISTS` in `TenantInitService` (plus a DbSet), and a new column needs an ALTER there (see task 1427 for the ALTER-before-CREATE ordering trap).
- `Coach.Tests` is xUnit + EF InMemory only; no WebApplicationFactory. "Endpoint tests" = calling the static helpers (`FilterOpToegang`, `HeeftToegang`, `DeelnemerEndpoints.VerwijderDeelnemer` style).
- Training detail has no per-item `HeeftToegang` check (list-filtered only); cursus and toets do. Pre-existing, out of scope.
- Sibling tasks on the CodeHub access port: 5830 per-participant rules, 5831 Cursus.Openbaar, 5832 group join codes. The ticket title said "per-participant access" but its body was group-only, so the title was narrowed and 5830 owns individuals.

Pattern for next time: when a spec says "reuse the existing access table for a new grant kind", read the VISIBILITY RULE (default-open vs default-closed) and every writer of that table (replace-all endpoints) before trusting the one-line design.

# Coach OS per-participant access (5830): add a second grant kind as an additive table, keep one resolver

Task 5830 (board 8, 2026-10-18), backlog refinement to `refined`, value 34 / effort 8 / urgency 21 / risk 30 / intent 74 (preset was 55/3/55). No code written. Repo: <github-org>/coachingplatform, read from `origin/develop` (local clone 134 commits behind `main`; never read its working tree).

## Design call (the ticket said "either extend GroepToegang or introduce a generic table")
Picked a NEW additive table `DeelnemerToegangen` (GebruikerId, SoortItem, ItemId, VerleendDoor, VerleendOp), shaped like the existing `DeelnemerPakketToegang`, created with `CREATE TABLE IF NOT EXISTS` in `TenantInitService` (tenant DBs are per-tenant SQLite, no EF migrations).
- Extending `GroepToegangen` is worse: `GroepId` is NOT NULL, and `PUT /api/groepen/{id}/toegang` deletes every row with that GroepId, so mixed-subject rows in one table make the replace-all writer ambiguous.
- A generic `ToegangRegel` table needs a data migration of all existing group rows for no functional gain today. The item kind is already a free string, so bundles ("bundel") reuse either design.

## Visibility rule to carry over (union, default-open)
Visible iff the item has NO rules of either kind, OR the user is in a granted group, OR the user was granted directly. Consequence: the first direct grant on an open item restricts it for everyone else. That is the existing convention (same as the first group grant), so it was kept; the spec makes the panel warn before saving instead of asking the owner.

## The seam
`ToetsEndpoints.FilterOpToegang` / `HeeftToegang` (static helpers, ~line 447) are the only resolver; callers are cursus list/detail/lesson/audio, toets list/detail, training LIST (training detail has no per-item check, pre-existing). Change those two helpers once and every endpoint follows. The sibling bundle task (5829) and join-code task (5832) reuse the same resolver, so 5830 should land first. Two traps in the same code (default-open makes bundled items public; the group access PUT is replace-all and the UI sends only trainings and tests, so saving wipes cursus rules) are written up in `coachos-bundles-5829-refined-no-rules-open-rule-and-group-access-put-replace-all-trap.md`; the 5830 spec carries the cursus-wipe fix as a Done-when item because per-item grants make that PUT even more dangerous.

## Cleanup obligations a new grant table adds
`DeelnemerEndpoints` delete path must remove the participant's rows (it already does this for `GroepLeden` and `DeelnemerPakketToegangen`); cursus/toets/training delete must remove rules for that item (cursus and toets do for `GroepToegangen`).

## Process notes
- The refinement skill file is 722 KB: `Read` refuses it. Use `sed -n a,bp | cut -c1-N` ranges; single lines can themselves be thousands of characters (the repo-mapping table).
- A sibling session's knowledge commit (5829) existed only in the diverged local knowledge clone (ahead 556 / behind 1505 vs origin/main) and was not on origin. Push through a scratch clone with exact-path staging; never `git add -A` there.

Pattern for next time: when a ticket adds a second subject to an access table, decide table shape by what the existing replace-all writer would do to the new rows, not by what is easiest to add.

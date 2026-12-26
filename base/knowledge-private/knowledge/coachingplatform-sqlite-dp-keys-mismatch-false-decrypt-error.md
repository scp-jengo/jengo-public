---
title: Coaching Platform's committed dev SQLite DB + DataProtection keys can be mismatched, producing false decrypt errors during live verification
source: JengoWork task 396 (Tests-module: resultaten inzichtelijk voor de coach)
type: discovery
date_integrated: 2026-08-16
tags: [coachingplatform, dataprotection, sqlite, live-verification, false-negative, worktree]
relevance_to_jengo: repo-specific gotcha that will otherwise waste a full debugging pass on any future session trying to live-verify a coachingplatform feature that touches deelnemer.Dossier
---

# Coaching Platform: committed dev DB + DataProtection keys can silently mismatch

## Core Claims

1. `<github-org>/coachingplatform`'s repo has `data/tenants/manon/coach.db` (+ `-shm`/`-wal`) AND
   `data/dp-keys/*.xml` (the ASP.NET Core DataProtection key ring) committed to git — a live,
   encrypted, seeded SQLite dev database checked in alongside the keys that encrypted it.
2. In a fresh `git worktree add` of this repo, both files check out together. If they were
   committed by different sessions/points in time (key rotated without re-encrypting the DB, or
   vice versa), `IDataProtector.Unprotect()` on any pre-existing `DossierRegel.WaardeVersleuteld`
   value throws `System.Security.Cryptography.CryptographicException: The payload was invalid`
   at the `CngAuthenticatedEncryptor.DecryptImpl` layer.
3. This fires deep inside `GesprekService.VoegToe()` (`GesprekService.cs:55-56`, the
   `dossierTekst` computation), for EVERY seeded deelnemer with dossier data (`els`, `jan`,
   `thomas`, `priya`, `a team member`, `jeroen` — all seeded users have `Dossier` entries; none are
   dossier-free) — meaning any driehoekschat request as any pre-seeded participant 500s.
4. A brand-new participant created via `POST /api/intake` with empty `Probleem`/`Lichaam`/
   `Deelname` fields has ZERO `DossierRegel` rows (the endpoint's `Regel()` helper only adds a
   row when the value is non-empty) — so it never calls `Unprotect()` and completely sidesteps
   the bug, still exercising the full driehoekschat prompt-building path.

## Key Concepts

- **DataProtection key ring**: ASP.NET Core's `AddDataProtection().PersistKeysToFileSystem(...)`
  stores AES key material as XML. `IDataProtector.Protect()`/`Unprotect()` need the SAME active
  key (by key ID inside the ciphertext header) to round-trip.
- **False negative via unrelated pre-existing code**: the failure is in the PRE-EXISTING dossier
  line, not in whatever new code a session is trying to verify — easy to misattribute to your
  own change if you don't read the stack trace carefully.

## Implications for Jengo

Any future live-verification of a coachingplatform feature inside `GesprekService`/driehoekschat
(or anything else reading `deelnemer.Dossier`) in a **freshly created worktree** should NOT
assume a `CryptographicException` here means anything about the change under test. Route around
it by testing against a fresh intake-created participant with no dossier data, exactly as done
for task 396's verification (see AGENT_PROGRESS.md entry, same date, same repo).

Do not attempt to fix the dp-keys/coach.db mismatch itself inside an unrelated task's PR — it's
a repo-hygiene issue that
needs its own deliberate look, not a silent side-fix bundled into whatever feature triggered the
discovery.

## Connections to Existing Knowledge

[[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]] — same repo, same shared-PR-9
branch convention this fix was pushed onto.
[[coachingplatform-tests-resultaten-396-changes-requested]] — the review round that found the
gap this task's fix closed.

## Actionable Takeaways

- Before live-verifying ANY coachingplatform feature that reads a seeded participant's
  `Dossier`, either (a) use a fresh no-dossier participant via `/api/intake`, or (b) expect and
  route around a `CryptographicException` on `Unprotect()` for pre-seeded users.

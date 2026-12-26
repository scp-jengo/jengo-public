# Refinement: ticket's literal symptom/diagnosis doesn't reproduce — check adjacent auth/identity paths before dismissing

**Date:** 2026-08-05

## What happened

Ticket claimed: a participant-profile GET endpoint requires the `coach` role, so a participant (deelnemer) gets 403 fetching their own profile even with their own id; proposed fix was either a new `/api/profiel` endpoint or an id-ownership JWT-claim check.

Reading the code first (`ClaimsHulp.MagBij`, `DeelnemerEndpoints.cs`) showed the ownership check (`IsCoach() || GebruikerId() == deelnemerId`) already existed, and had existed since the very first commit — not a recent fix. That's a strong "this may not reproduce" signal, so instead of drafting the ticket's proposed fix (which would have been a no-op), the live demo was hit directly:

Logged in through the demo login with a sample participant account and fetched the own-id profile with the bearer token: 200, full profile.

Confirmed: own-id access already works, live, in production. The ticket's literal diagnosis was wrong.

**The mistake that would have followed:** treating "doesn't reproduce" as "nothing to refine here, close it out" (or worse, drafting the ticket's proposed but redundant fix anyway). Neither is right when the *end-user complaint the ticket is trying to name* ("deelnemer can't see own profile") is plausible and the ticket was filed by someone actually testing the app.

## The actual gap — found by checking adjacent identity flows

The demo login (`/api/auth/login`) is one of *three* ways a session gets established in this app: direct login, an intake-chat flow, and IAM/SSO (Maendeleo). Grepping all three for how `deelnemerId` flows from backend response into frontend state (`auth.meldAan(token, rol, deelnemerId)`) showed:

- `Login.tsx` → passes `resultaat.deelnemerId` ✓
- `Intake.tsx` → passes `resultaat.deelnemerId` ✓
- `IamCallback.tsx` (SSO) → calls `auth.meldAan(token, rol)` — **no third argument**

And the backend SSO callback (`IamEndpoints.cs`) builds its redirect URL with only `iam_token` and `rol` — never `deelnemerId` — so there was nothing for the frontend to even read. A deelnemer logging in via SSO ends up with `auth.deelnemerId === null`, and the profile page silently renders blank (component returns `null` early) — a *different* code path producing the *same* user-facing complaint ("I can't see my profile") that the ticket described.

## The generalizable pattern

1. **Verify the literal claim live before drafting a fix for it** — this is already the freshness-pre-check discipline in the refinement skill, but the corollary matters just as much: if it does NOT reproduce, don't stop there.
2. **A ticket's stated mechanism can be wrong while the underlying complaint is real.** The reporter observed a real symptom (can't see own data) and guessed at a plausible-sounding cause (role check) that happened to not be the actual cause.
3. **When an app has more than one auth/session-establishment path (direct login, SSO, magic link, API key, impersonation, etc.), a bug reproducible on one path and not another is common** — each path independently threads identity data (user id, tenant id, role) from backend response into frontend/session state, and it's easy for one path to be built complete while another silently drops a field. Diff the paths' code side by side (grep the shared sink function — here `auth.meldAan`/`sessie.bewaar` — across all call sites) rather than trusting that "login works" means all login *paths* work.
4. Refine the ticket to the *verified* gap, not the *originally claimed* one — reframe title/Problem/Solution around the real mechanism, and use Technical notes to explicitly say what was checked and found NOT to be the problem (saves the implementing agent from re-treading the same false lead).

## Reuse

Whenever a backlog/bug ticket names a specific endpoint + specific auth mechanism as the cause of a "can't access my own data" symptom:
- Read the code path first; if the described check already looks correct, live-verify with a real login before accepting the diagnosis.
- If it doesn't reproduce, don't close/dismiss — grep for every other place the same kind of identity data gets set into session/auth state, and diff them. The real bug is often one path over from the one described.

See also: `refinement-architectural-reframe-when-spec-mismatches-codebase.md` (mechanism mismatch, different codebase reality) and `refinement-feature-already-built-narrow-to-connective-tissue-gap.md` (storage exists, real gap is wiring) — this is a third variant: *symptom* is real, *named* mechanism is already fixed, *actual* mechanism is a sibling code path with the same shape bug.

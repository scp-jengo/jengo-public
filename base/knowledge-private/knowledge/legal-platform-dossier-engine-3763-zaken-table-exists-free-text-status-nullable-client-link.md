# Legal Platform 3763 (dossier engine): the dossier already exists as `zaken`, and the client link must be able to come late

**Date:** 2026-09-20 - **Task:** 3763 (JengoWork board 70), refined to `refined`, value 55 / effort 13 / intent_confidence 65.
**Related:** [[legal-platform-board70-roadmap-repo-state-and-mangled-path-3765]], [[legal-platform-auth-roles-3762-lango-is-not-an-idp-iam-now-has-consumer]], [[legal-platform-client-portal-3768-poc-portal-exists-ai-chat-is-not-staff-messaging]], [[legal-platform-email-intake-3770-vault-is-shared-inbox-and-shared-channel-service]]

## What the code said (develop, 60eede8, fetched via the `github.com-<github-org>` SSH alias)

The ticket was four Dutch bullets (create, phases, event timeline, client link) and read greenfield, but
`app/main.py` already has the dossier under the name **`zaken`** (Dutch "case"):

1. **Status is free text.** `PUT /api/notaris/zaak/{id}/status` does `UPDATE zaken SET status=?` with whatever string
   the body carries (default `lopend`). No transition rules, no actor, no history, no tenant scope. Seed data and the
   notary list use `intake` / `lopend` / `afgerond`, so the ticket's six phases need a mapping
   (intake -> concept, lopend -> in behandeling, afgerond stays).
2. **`zaken.type` is free text with inconsistent spellings.** `DIENSTEN` has `BV` and `huwelijkse voorwaarden`, the
   intake prompt emits `bv_oprichting` and `huwelijkse_voorwaarden`, and the fallback is `anders`. A controlled type
   list therefore needs a normalisation step in the migration, not just a new dropdown.
3. **`zaken.client_id` is NOT NULL, one client per dossier, no parties.** Sibling 3769 (WhatsApp) creates a *draft
   dossier before any account exists* and sends a set-password link afterwards, and 3770 (e-mail) does the same. So
   "linked to a client account" has to mean linkable after creation; in SQLite that is a table rebuild, not an ALTER.
4. **No timeline anywhere.** Events are scattered: `kb_items` (intake form), `bestanden`, `doc_versies`, `chat_berichten`.
   There is no mail code at all, so the "mail sent" event type can be defined but has no writer until 3770.
5. **No test suite** (`test_flow.py`/`test_intake.py` are root scripts). Siblings already assume `pytest` + TestClient;
   the spec names `tests/test_dossier_engine.py` and leaves the runner to 3762's PR.

## Sibling constraints folded into the spec

3768 wants "status and timeline in plain client wording" -> each timeline entry carries an internal/client-visible flag
and a Dutch client label. 3764 wants the confirmed summary "shown on its timeline". 3767 packages restrict dossier
types per tenant -> types come from a per-tenant list. 3765 needs parties and amounts from the dossier.

## Judgement calls (in the confidence comment, not escalated)

Linear phase flow with reopen from `afgerond` (reason required) and `gesloten` final; staff-only phase changes, no
automatic moves; party role list left open. Predecessor chain 3761 -> 3762 named as HARD PREDECESSORS in the first
Done-when box, so it stayed `refined` instead of `needs input`.

## Process notes

- Auto-advance to `refined` did NOT fire with `intent_confidence` in the same PUT (fourth confirmation on this board,
  see the 3054/3764/3770 notes); the explicit status PUT worked first time. Read `.status.status` off the PUT response.
- A five-area ticket blew the 2485 cap twice (2793, then 2628) before landing at 2455. A Python builder with the
  length assert, the ASCII assert and the live-status guard *before* the urllib PUT (no curl, no pipe, no scratch
  hand-off) is the safe shape; the 3767 note explains why `build | curl` is not.
- Task URL slug (`.../task/x29FbXGN2Z`) is a UI id; `GET /api/v2/task/<slug>` returns SPA HTML. Use the numeric id.
- `skills/clickup-refinement.md` still cannot be `Read` whole (708 KB); Phase 2.5-4 live at lines ~158-310, `limit<=50`.

## Reuse

Any "build the core module" ticket on board 70: grep `app/main.py` for the Dutch noun first (dossier = `zaken`,
document = `doc_versies`, message = `chat_berichten`), check which sibling tickets create the entity *before* its
owner exists (nullable links), and fold the siblings' stated needs into Done-when so the foundation ticket is not
re-opened by every consumer.

---
title: Partial false-premise tickets need a graduated disposition, not the total-fabrication needs-input escalation
type: pattern
date_integrated: 2026-08-06
tags: [clickup-refinement, false-premise, needs-input, disposition]
relevance_to_jengo: extends [[refinement-migration-ticket-references-code-that-was-never-built]] — that doc only covers the "everything named is fake" case; this covers the more common "mostly real, one or two sub-claims are false" case, which needs a different disposition
---

# Partial false-premise ≠ total fabrication — don't over-escalate

## Core claim

The false-premise check (grep every named entity, check the presupposed
architectural concept) can fire "true" on some sub-claims of a ticket while
the ticket's overall thrust is completely legitimate and buildable. Treating
any false-premise hit as grounds for `needs input` (the total-fabrication
disposition) wastes a real, well-scoped ticket's refinement cycle. The correct
response scales with how much of the ticket survives verification:

- **All/most named entities are fake, core premise doesn't hold** → `needs input` (see [[refinement-migration-ticket-references-code-that-was-never-built]])
- **Most of the ticket is real and buildable, one or two sub-claims/assumed concepts are false** → refine normally, but correct the false parts explicitly (Audit line for a wrong claim per pitfall #6, a scoped Technical note for a presupposed-but-missing architectural concept) — do not escalate to `needs input`

## What happened

Task 869eej1z6 ("AI-metering per tenant en per deelnemer") is on the same list
fabricated tickets in [[refinement-migration-ticket-references-code-that-was-never-built]]
(869eed8cd, 869eed8hn) — but it is a later, separate ticket (`869eej1z6` vs.
the `869eed8*` batch), not part of that same creation cluster.

Given the list's recent fabrication rate, the false-premise check was run
proactively even though this ticket has no migration/backfill phrasing — it's
an honest "nothing is measured today, build logging" feature request. Two
architectural claims in the ticket did NOT hold up:

1. **"per tenant"** — zero hits for `tenant`/multi-tenancy anywhere in the
   repo (working tree, `origin/main`, `.cs`/`.ts`/`.tsx`). The app is a single
   client (a pilot) with a flat `Gebruiker` model, no org/studio
   boundary at all.
2. **"Plan-generaties (plan-stap AI en plan-coach)"** — no AI call exists for
   plan generation. `Seed.StandaardPlan` is a static template method; there is
   no `/plan-coach` endpoint or AI-driven plan step anywhere.

But the rest of the ticket checked out completely real: `LlmService.Vraag`
(chat, called from `GesprekService.VoegToe` and `PubliekEndpoints`) genuinely
discards the LLM API response's token-usage field today; `SpraakService.MaakAudio`
(ElevenLabs) genuinely has no character-count tracking; the meditation
script-writer (`POST /api/meditaties/schrijf`) and editor (`PUT
/api/meditaties/{id}`) both genuinely exist and match the ticket's
"schrijf/bewerk" framing exactly. 3 of 4 named AI-action categories were real;
1 of 4 ("plan-generaties") was not; the "per tenant" scoping assumption was
architecturally absent but trivially satisfiable with a placeholder value.

## Disposition applied

Refined normally (`backlog` → `refined`), not `needs input`:
- Dropped "plan-generaties" from Done-when (nothing to instrument) and added
  an explicit `Audit:` line in Technical notes naming the discrepancy —
  per pitfall #6, corrected without silently deleting the claim from the
  record.
- Added a Technical note that no `Tenant` entity exists; specified a
  low-stakes, reversible default (log a constant/config-driven tenant
  identifier for forward compatibility) rather than gating the whole ticket
  on a the owner decision — this is not a "production-config approach" or
  "live-prod correctness" call the pre-implementation-gate rule requires
  escalating; it's an easily-changed placeholder in a measurement-only
  foundation ticket that explicitly defers its real numbers to later.

## Why this distinction matters

The total-fabrication disposition (`needs input`, comment naming the empty
checks, no description rewrite) exists because there is nothing true left to
refine against — writing a spec would either invent scope or hand an
implementing agent a dead end. That does not apply when 75%+ of a ticket's
concrete claims verify and the false parts are narrow, correctable, and don't
change the overall shape of the work. Escalating this class to `needs input`
anyway would stall a real, buildable, low-risk ticket for no reason and train
future sessions to over-trigger on a single false sub-claim.

## Signal to use when deciding which bucket applies

After running the false-premise check (grep every named entity + the
presupposed architectural concept):
- Count how many of the ticket's *distinct, concrete claims* verify vs. fail.
- If the failures are isolated to a minority of claims AND each failure has an
  obvious low-stakes resolution (drop from scope + Audit line, or a
  placeholder default that doesn't require picking between production
  approaches) → refine normally with corrections inline.
- If the failures span the majority of named entities, or the core mechanism
  the ticket depends on doesn't exist, or the fix requires a real judgment
  call with production consequences → `needs input`.

## Connections

- [[refinement-migration-ticket-references-code-that-was-never-built]] — the total-fabrication case this pattern is graduated from.
- `clickup-refinement.md` pitfall #6 (unverified ticket-claimed counts/mechanisms) — this is the disposition-level generalization of that pitfall's "surface as Audit line" instruction.
- `clickup-refinement.md`'s pre-implementation human go-ahead gate — clarifies that a low-stakes placeholder default does NOT qualify as the kind of decision that gate is for.

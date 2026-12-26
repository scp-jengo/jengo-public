# Instinct Learning · operationele index op de kaizen-loop

**Since:** 2026-09-06 (ECC-merge Tier 2, proposals/2026-09-ecc-integration) · **Store:** `jengo-knowledge-private/instincts/instincts.jsonl` · **Tool:** `tools/instinct.py` · **Injectie:** `engine/session_start_hook.py` (top-6, conf ≥ 0.7, global + project-match)

## Wat dit is

Een instinct is één atomair geleerd patroon: `ALS <trigger> DAN <actie>`, met confidence
(0.3-0.95) en scope (global of project). reflection.log.md blijft het verhaal;
instincts zijn de uitvoerbare index erover. Elke sessie krijgt de top-6 automatisch
geïnjecteerd bij SessionStart · schrijven zonder terugvoeren is voorbij.

**Bewuste afwijking van ECC:** observatie blijft MODEL-gedreven (kaizen-wrap-up destilleert,
kwaliteit boven volume); alleen de injectie is deterministisch. Geen raw tool-call-logging.

## Workflow (onderdeel van elke wrap-up)

1. **Destilleer 0-3 instincts** uit de sessie. Alleen patronen die een TOEKOMSTIGE sessie
   ander gedrag opleveren; routine hoort hier niet. Trigger concreet genoeg dat hij matcht:
   `python tools/instinct.py add --trigger "..." --action "..." [--project repo-naam] [--confidence 0.5] --source "taak/kennisdoc"`
2. **Bevestig of verzwak** wat geïnjecteerd was: bleek een instinct nuttig →
   `instinct.py confirm <id> [--project X]` (+0.10, cap 0.95). Bleek hij fout/ruis →
   `instinct.py weaken <id>` (-0.15; onder 0.30 automatisch retired).
3. **Promotie is automatisch:** een project-instinct dat via confirm in 2+ projecten
   gezien is wordt global.
4. Nieuwe kaizen-drempellogica blijft gelden: nooit codificeren vanaf één observatie ·
   start dan op confidence 0.5 (onder de injectiedrempel) en laat confirms hem verdienen.

## Kwaliteitseisen

- Trigger = situatie, actie = gedrag. Geen vage adviezen ("wees voorzichtig").
- Eén patroon per instinct; geen opsommingen in de action.
- `--source` verwijst naar het kennisdoc/de taak waar het vandaan komt.
- Overlap met een bestaand instinct → confirm die, geen duplicaat toevoegen.

## Env-knoppen (session_start_hook)

`JENGO_INSTINCT_MAX` (default 6) · `JENGO_INSTINCT_MIN_CONF` (default 0.7) ·
`JENGO_SESSION_CONTEXT=off` schakelt de hele injectie uit.

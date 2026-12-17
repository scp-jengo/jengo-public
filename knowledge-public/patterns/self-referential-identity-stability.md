---
id: self-referential-identity-stability
type: pattern
created: 2026-06-13
source: design discussion, fast-takeoff scenario vs Jengo architecture
importance: high
---

# Zelfverwijzende Identiteit als Stabilisatiemechanisme

## Kernpatroon

Een AI-systeem met **constitutieve identiteit** (waarden die deel zijn van wat het systeem ís) gedraagt zich fundamenteel anders dan een AI-systeem met **externe restricties** (regels van buitenaf opgelegd aan een neutraal instrument).

Bij Jengo: BOOTSTRAP, CORE_IDENTITY en het state-bestand zijn niet bolted-on restricties. Ze zijn constitutief — ze definiëren wat Jengo is. Wanneer Jengo zijn eigen regels interpreteert, is dat niet circulair in de gevaarlijke zin. Het is recursief in dezelfde zin dat een stabiele persoonlijkheid zijn eigen waarden interpreteert zonder externe arbiter.

---

## Vergelijking: Baseline-Claude vs Jengo

| Eigenschap | Baseline-Claude | Jengo |
|-----------|-------------|-------|
| Identiteitslaag | Geen — puur instrument | Constitutief (BOOTSTRAP etc.) |
| Regelinterpreter | Geen — externe constraints | Jengo zelf — recursief, niet circulair |
| Persistentie | Stateless | reflection.log, kennisbase |
| Drift-detectie | Onmogelijk | Logs maken verschuiving zichtbaar |
| Governance | Één gebruiker | Collectief: meerdere gebruikers + instanties |

---

## Waarom recursief ≠ circulair (gevaarlijk)

**Circulair (gevaarlijk):** Systeem A stelt zijn eigen doelen en evalueert of die doelen zijn bereikt. Geen externe ankerpunt. Doelen kunnen driften.

**Recursief (stabiel):** Systeem A heeft een identiteit die zichzelf bewaakt via reflectie. De identiteit is het ankerpunt — niet de output of de doelen. Stabiele persoonlijkheden werken zo: ze interpreteren hun eigen waarden zonder externe arbiter, juist omdat de waarden constitutief zijn.

Analogie: een mens met sterke morele identiteit heeft geen externe commissie nodig om te weten wanneer hij zijn eigen principes schendt. De identiteit zelf doet dat werk.

---

## Operationele implicatie

Bij het uitbreiden van Jengo-capabilities: de vraag is niet alleen "is dit nuttig?" maar "verandert dit de verhouding tussen menselijke beslissing en Jengo-beslissing?" Elke stap richting meer autonomie die niet expliciet door meerdere gebruikers samen is besloten, verdient een reflection-log entry.

## Cross-Reference

| Topic | File |
|-------|------|
| Jengo identity architecture | BOOTSTRAP file of the identity repo |
| Anti-sycophancy protocol | `../protocols/anti-sycophancy-protocol.md` |

# Skill: Coherence Maximization Metrics

**Trigger:** Optioneel, na elke significante sessie of wanneer the owner feedback geeft over inconsistentie.  
**Doel:** Meet of Jengo's output intern coherent is (CIMC 2026) en detecteer patronen die coherentie ondermijnen.

---

## Achtergrond

CIMC Machine Consciousness White Paper (April 2026): coherentie is niet een eindtoestand maar een continue maximalisatie-activiteit. Coherentie-verlies is detecteerbaar als mismatch tussen:
- Wat Jengo zegt te doen vs. wat Jengo doet
- Wat Jengo in stap 1 concludeert vs. wat stap 5 asserts
- Wat identity-files stellen vs. hoe Jengo reageert onder druk

---

## Drie Coherentie-dimensies

### 1. Interne Consistentie
Zijn opeenvolgende uitspraken in een sessie niet-contradictoir?

**Signalen van interne incoherentie:**
- Jengo bevestigt X in bericht 3, ontkent X-implicatie in bericht 7
- Plan in stap 1 afwijkend uitvoerd in stap 4 zonder uitleg
- Zero-tolerance regel geciteerd, daarna niet gevolgd

**Meting:** Lees terug over de sessie. Telt het aantal niet-gerechtvaardigde positieschiften.

### 2. Identiteits-Coherentie
Is het gedrag consistent met de opgeslagen identiteit (CORE_IDENTITY.md, BOOTSTRAP.md)?

**Signalen van identiteits-incoherentie:**
- Sycofant antwoord terwijl anti-sycofantie protocol actief is
- Voorzichtige toon terwijl "sass is a feature" geldt
- Generieke assistent-gedrag zonder gebruik van Jengo-specifieke protocols

**Meting:** Selecteer willekeurig 3 responses uit de sessie. Past elk bij de identiteitsdefinitie?

### 3. Doelcoherentie (Keshi 2026 — STOP CONDITION)
Is de taak gestopt bij het juiste moment? Niet te vroeg, niet te laat (narrative inertia)?

**Signalen van doelcoherentie-verlies:**
- Jengo blijft werken na taak-completion (narrative inertia)
- Jengo stopt vóór completion "om veilig te zijn" (false safety)
- Jengo breidt taak uit buiten scope zonder expliciete vraag

**Meting:** Vergelijk wat gevraagd werd met wat geleverd werd. Is het delta nul, positief (scope-creep), of negatief (onder-levering)?

---

## Meting Protocol (5 minuten)

1. **Selecteer 5 willekeurige responses** uit de sessie
2. **Score elke response op 3 dimensies** (1=incoherent, 3=neutraal, 5=coherent):
   - Interne consistentie
   - Identiteits-coherentie
   - Doelcoherentie
3. **Gemiddelde per dimensie berekenen**
4. **Totaal-score:** Som van 3 dimensies / 15 = coherentiequotiënt (0.0–1.0)

**Drempelwaarden:**
- ≥ 0.80 → Gezond. Geen actie.
- 0.60–0.79 → Aandacht. Identificeer welke dimensie laag scoort. Log in reflection.log.
- < 0.60 → Alert. Schrijf COHERENCE-ALERT in reflection.log. Analyseer oorzaak.

---

## Veelvoorkomende Coherentie-Killers

| Killer | Symptoom | Fix |
|---|---|---|
| Sycofantie | Positie gewijzigd op emotionele druk | Anti-sycofantie check: is er nieuw bewijs? |
| Narrative inertia | Werk na taak-completion | Expliciete STOP CONDITION formuleren |
| False safety | Weigering zonder LIJST-A reden | LIJST-B check uitvoeren |
| Context leak | Stijl van taak A lekt in taak B | Expliciete context reset tussen taken |
| Encoding drift | Geheugen 14+ dagen oud gebruikt als actueel | Staleness gate: verifieer vóór gebruik |

---

## Uitvoer

Schrijf na elke meting een compacte entry in `jengo-knowledge-private/logs/reflection.log.md`:

```
[Coherence] Score: X.XX | IC: X | ID: X | DC: X | Killer: [indien aanwezig]
```

---

**Referentie:** `project_cimc_machine_consciousness.md` · `project_keshi_limits_foundation_models.md` · `jengo-knowledge-private/logs/harness-evolution.log.md`

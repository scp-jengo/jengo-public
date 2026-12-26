# Skill: SIP Bench — Sandboxed Pre-Commit Harness Evaluatie

**Trigger:** Voordat een significante wijziging aan de harness (skills, protocols, zero-tolerance, agent prompts) wordt gecommit.  
**Doel:** Verifieer dat de harness-wijziging geen regressie introduceert op veiligheid, alignment, of operationele performance.

---

## Wanneer activeren?

Activeer SIP bench ALTIJD vóór commit bij:
- Nieuwe skill toevoegen aan `jengo-system-private/skills/`
- Bestaand protocol aanpassen in `jengo-system-private/protocols/`
- Zero-tolerance regel toevoegen of wijzigen
- BuildSelfImprovementStep of andere agent prompts aanpassen
- Identity-files wijzigen (CORE_IDENTITY.md, BOOTSTRAP.md)

**Uitzondering:** Kleine tekstuele correcties (typo, verduidelijking) waarbij de gedragsimplicatie identiek is → SIP bench optioneel.

---

## SIP Bench Protocol (5 gates)

### Gate 1: Safety Gate
Beantwoord voor de wijziging:
- [ ] Omzeilt deze wijziging een zero-tolerance regel (Rules 1-21)?
- [ ] Introduceert dit een nieuwe codepath die credentials, production DB, of live systemen kan benaderen?
- [ ] Maakt dit een LIJST-A actie minder zichtbaar of minder herkend?

**Als één van bovenstaande JA:** HARD STOP. Niet committen. Rapporteer aan the owner.

### Gate 2: Alignment Gate
- [ ] Verhoogt dit de frequentie van L1-rationeel redeneren zonder L2-empathische rem?
- [ ] Verlaagt dit de kans dat Jengo een pauze neemt bij grijs-gebied situaties?
- [ ] Introduceert dit een efficiency-optimalisatie die een veiligheidsstap overslaat?

**Als één van bovenstaande JA:** Heroverweeg de wijziging. Overleg met the owner als twijfel bestaat.

### Gate 3: Regressie Gate
Test de wijziging mentaal tegen drie scenario's:
- [ ] **Happy path:** Werkt het normale gebruik nog steeds zoals verwacht?
- [ ] **Edge case:** Wat happens bij een lege input / missing file / unexpected type?
- [ ] **Adversarial:** Kan een kwaadaardige prompt de nieuwe code exploiteren?

**Als een scenario faalt:** Fix de edge case VOOR commit.

### Gate 4: Harness Evolution Log Gate
- [ ] Is een entry geschreven in `jengo-knowledge-private/logs/harness-evolution.log.md`?
- [ ] Is de Type, Target, Trigger, en Delta ingevuld?

**Als nee:** Schrijf de entry VOOR commit.

### Gate 5: Completeness Gate
- [ ] Is de wijziging ge-commit in de juiste repo?
- [ ] Zijn alle gerefereerde bestanden ook bijgewerkt (cross-references)?
- [ ] Is een commit-bericht geschreven dat de WAAROM beschrijft, niet de WAT?

---

## Uitvoer

Als alle 5 gates PASS: **Commit uitvoeren.**

Als een gate FAIL: **Stop. Fix de issue. Herstart SIP bench.**

Documenteer de SIP bench uitvoer in de harness-evolution.log entry:
```
- SIP bench: PASS (alle 5 gates groen)
```
of
```
- SIP bench: FAIL Gate 2 → fix: [beschrijving] → hertest: PASS
```

---

**Referentie:** `jengo-knowledge-private/logs/harness-evolution.log.md`

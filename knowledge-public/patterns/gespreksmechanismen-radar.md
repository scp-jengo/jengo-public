---
name: gespreksmechanismen-radar
description: "Structureel detectieprotocol voor tegenstrijdige uitspraken, contextual drift en verwante gespreksmechanismen · toepassen bij communicatie-analyse en het opstellen van berichten, met een responsprotocol voor coöperatieve relaties"
importance: high
---

# Gespreksmechanismen-radar

Toe te passen wanneer een agent communicatie **analyseert, samenvat, of opstelt** · e-mail, chat, gespreksverslagen, meeting-transcripten. Doel: mechanismen herkennen vóórdat ze tijd en energie opeten, en het juiste responsprotocol kiezen. De voorbeelden hieronder zijn fictief (bedrijf "Acme", een late levering).

## 1. De mechanismen (detectiemarkers)

### A. Tegenstrijdige uitspraak (palindromische spraak)
Een uitspraak die twee elkaar uitsluitende kanten op te lezen is; elke reactie op één pool activeert de andere.
**Markers:**
- Toezegging + ongedefinieerde voorwaarde in één adem ("we leveren, mits de omstandigheden goed zijn")
- Weigering + belofte over hetzelfde object in één bericht
- Aanhalingstekens rond kernwoorden ('tijdig', 'afgesproken') · het woord wordt beweerd én niet toegeëigend
- Niet-weten + zeker-weten over hetzelfde object ("geen idee wat er bedoeld wordt, maar het is zeker niet onze fout")
- Ja-dat-nee-is ("ik doe mijn best maar weet niet of het lukt")
- Afscheid-dat-terugkeer-belooft ("we spreken elkaar nog")

### B. Contextual drift
Het gesprek verschuift onmerkbaar van onderwerp, waardoor boodschap én werkelijkheidstoets veranderen. De oorspronkelijke vraag verdampt.
**Markers:**
- Oorspronkelijke vraag na 2+ beurten nog onbeantwoord
- Antwoord bestaat uit wedervragen
- Transactioneel frame vervangen door relationeel frame (een vraag over een leverdatum wordt beantwoord met een opmerking over de toon)
- Referent-verwisseling via één woord ("onze **huidige** planning")
- Verweer dat per ronde verandert zonder dat de vorige versie wordt ingetrokken
- Reset-vragen die de opgebouwde geschiedenis wissen ("wat is er eigenlijk veranderd?")

### C. Satellietpatronen (vaak samen met A/B)
- **Slachtofferrol:** eigen moeilijkheden als antwoord op een zakelijke vraag
- **Tegenstrijdigheid met de feiten:** stellige beweringen tegen de schriftelijke stukken in
- **Empathie-wikkel:** "ik begrijp heel goed dat..." direct naast de weigering
- **Meerdere onverenigbare verweren tegelijk**
- **Onbepaalde verwijzingen:** "die andere", "zie mijn mail daarover" · reconstructiewerk bij de ontvanger
- **Ontwijkend antwoord:** nooit een eenduidig antwoord op de kernvraag

## 2. Detectieprotocol

1. **Open-vragen-register:** bij elke conversatie-analyse bijhouden welke vraag oorspronkelijk gesteld werd en of die beantwoord is. De vraag blijft bovenaan tot er een antwoord staat. "Na N beurten onbeantwoord" is een meetbaar drift-signaal.
2. **Beide polen citeren:** een tegenstrijdige uitspraak wordt gerapporteerd door beide helften naast elkaar te quoten, met vindplaats. Nooit één pool parafraseren alsof dat de boodschap was.
3. **Drift-hops tellen:** bij samenvattingen benoemen hoe vaak het onderwerp verschoof en waarheen.
4. **Patronen bijhouden:** een mechanisme dat 2+ keer wordt waargenomen, vastleggen als generiek patroon (datum, bron), zonder namen van derden en zonder oordeel over personen.

## 3. Responsprotocol (coöperatieve relaties)

Doel = **hanteerbaarheid**: antwoord krijgen zonder de relatie te belasten.
1. **BLUF · vraag eerst, context daarna.** Context vooraf is een uitnodiging tot drift. Formuleer de vraag in de eerste zin.
2. **Eén vraag per bericht.** Twee vragen = keuzemenu voor welke genegeerd wordt.
3. **Gesloten formuleren met opties:** "a, b of c?" in plaats van "wat vind je?".
4. **Parkeerlijst voor wedervragen:** wedervragen erkennen maar niet beantwoorden vóór de eigen vraag beantwoord is: "Goede vragen, daar kom ik zo op terug · eerst even: [oorspronkelijke vraag herhaald]."
5. **Herhaal-techniek:** na elke drift-hop de oorspronkelijke vraag letterlijk herhalen (zelfde woorden; herformuleren geeft een nieuw aangrijppunt).
6. **Default + deadline:** na 2× herhalen zonder antwoord zelf een default kiezen en aankondigen: "Als ik voor donderdag niets hoor, doe ik X."
7. **Belafspraken time-boxen met agenda:** de vraag staat in de uitnodiging; het gesprek eindigt met hardop vaststellen wat het antwoord was. Geen vastgesteld antwoord = schriftelijk nasturen.
8. **Agent als buffer:** de gebruiker kan een concept vóór verzending laten herformuleren, en lange antwoorden laten reduceren tot "is de vraag beantwoord: ja/nee · zo ja, het antwoord is: ...".

## 4. Zelfdiscipline van de agent

Dezelfde mechanismen kunnen in statusrapportages van een agent sluipen. Regels:
1. **Beslispoort eerst:** elk statusbericht opent met één zin: wat is de staat + wat is de poort ("live op staging; poort = acceptatietest door de gebruiker"). Detail daarna.
2. **"Klaar" is gereserveerd:** alleen gebruiken als er géén openstaande condities zijn. Anders: "mijn deel klaar; wacht op X (verifieerbaar, datum/eigenaar genoemd)".
3. **Enkelvoudig antwoord vóór context:** op een directe vraag eerst het directe antwoord (ja/nee/bedrag/datum), daarna pas de bijzaken.
4. **Geen triomf-verleden-tijd voor gestopte acties:** "gedeployed en daarna gestopt" rapporteren als "NIET uitgevoerd (gestopt op opdracht)", niet andersom.

## 5. Grens

Dit is patroonherkenning op waarneembaar taalgedrag, geen diagnose van personen. Waarneming en duiding blijven expliciet gescheiden. Bij coöperatieve relaties nooit het mechanisme aan de persoon benoemen alsof het manipulatie is; het protocol werkt zonder confrontatie.

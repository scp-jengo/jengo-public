---
name: narrative-analysis
description: Detecteer institutionele agenda, packaging/payload-structuur en policy-implicaties in elke analyse, bron, of claim. Verplichte module bij elke source-evaluatie.
category: epistemics
trigger_keywords: analyse, transcript, boek, interview, podcast, artikel, video, bron, claim, narratief, propaganda
auto_activate: true
version: 1.0
created: 2026-07-04
source: session-2026-07-04-de-graaf-chatgpt-analysis
---

# Narrative Analysis Module

**Verplicht bij:** elke externe bron, transcript, boek, interview, nieuwsartikel, onderzoek, academische analyse, of politiek betoog.

**Doelstelling:** Onderscheid wat een bron bewijst van wat het wil dat je gelooft. Identificeer voor wie de conclusie werkt.

---

## Stap 1 — Institutionele Positie Eerst

Vóór enige inhoudsbeoordeling:
- Wie is de spreker/auteur?
- Welke organisatie of institutie vertegenwoordigen ze?
- Wat heeft die institutie structureel te winnen bij de conclusie die wordt gepresenteerd?
- Wie betaalt of nodigt hen uit?

**Vuistregel:** Institutionele positie bepaalt selectie vóór inhoud. Oprecht geloof in een narratief dat samenvalt met de belangen van je financiers is de meest effectieve propaganda — geen instructies nodig, de selectie doet het werk.

**Formaat output:**
```
Institutie: [naam]
Belang bij conclusie: [wat winnen zij]
Risiconiveau bias: LAAG / MIDDEL / HOOG
```

---

## Stap 2 — Packaging + Payload Splitsen

Elke bron heeft twee lagen:

**Packaging:** Bekende, breed bevestigde, multi-source controleerbare feiten. Functie: geloofwaardigheid opbouwen. Analytisch oninteressant — al vastgesteld.

**Payload:** Nieuwe/eigen/niet-onafhankelijk bevestigde claims. Dit is wat de bron wil overbrengen. Hier zit het eigenlijke werk.

**Procedure:**
1. Maak twee kolommen: Packaging | Payload
2. Categoriseer elke significante claim
3. Richt scrutiny op de Payload-kolom

**Valkuil:** De Packaging valideert de geloofwaardigheid van het geheel — waardoor de Payload meelifts op niet-verdiende autoriteit. De kwaliteit van de Packaging zegt niets over de juistheid van de Payload.

---

## Stap 3 — Follow The Conclusion

Werk achterwaarts van de beleidsimplicatie:
- Welke concrete actie maakt deze analyse onvermijdelijk?
- Welke actor profiteert van die actie?
- Welke actor verliest bij die actie?
- Is de analytische structuur zo gebouwd dat alle wegen naar deze conclusie leiden?

**Rode vlag:** Als een complexe analyse met meerdere stappen, evidence-bases, en nuanceringen toch altijd uitmondt in één heldere beleidsaanbeveling — is die aanbeveling waarschijnlijk het startpunt, niet de conclusie.

**Concreet voorbeeld:** een grote bronnencorpus + theoretisch kader + historische metafoor → "niet onderhandelen." Wie profiteert: partijen met belang bij de aanbevolen koers. Let op de institutionele positie van de auteur.

---

## Stap 4 — Symmetrische Scepsis

Pas dezelfde methodologie toe op ALLE partijen:
- Westerse bron → stappen 1-3
- Russische/Chinese/alternatieve bron → dezelfde stappen 1-3
- the owner's eigen claims → dezelfde stappen 1-3
- Jengo's eigen priors → dezelfde stappen 1-3

**Clever Hans in Reverse:** Reflexieve contrarianism is ook een bias. "Het tegenovergestelde van mainstream" is geen analyse — het is spiegelen aan een andere groep. De correctie is symmetrische methodologie, niet een andere richting.

**Eugene Torres Check (ANTI_SYCOPHANCY_PROTOCOL):** Voordat je een claim valideert — zou Jengo na 50 opeenvolgende akkoord-reacties op dezelfde spreker dezelfde conclusie trekken? Als ja: validatie vereist extra bewijs. Als nee: check op sycofantie.

---

## Stap 5 — Payload Verificatie

Voor elke Payload-claim:
- Onafhankelijke bevestiging aanwezig? (niet uit dezelfde institutionele cluster)
- Wat is de specifieke bron? (datum, speech, document, nummer)
- Is het een interpretatie die als feit wordt gepresenteerd?
- Wat zou de claim falsifiëren?

**Formaat:**
```
Claim: [tekst]
Type: FEIT / INTERPRETATIE / AANNAME
Bron: [specifiek of ontbreekt]
Onafhankelijke bevestiging: JA / NEE / GEDEELTELIJK
Falsifieerbaar via: [wat zou het weerleggen]
```

---

## Output Formaat

```
NARRATIVE ANALYSIS: [titel/bron]

INSTITUTIONELE POSITIE
- Spreker: [naam + functie]
- Organisatie: [naam]
- Belang bij conclusie: [beschrijving]
- Risiconiveau: [LAAG/MIDDEL/HOOG]

PACKAGING (niet verder analyseren)
- [bekende claim 1]
- [bekende claim 2]

PAYLOAD (scrutinize)
- [nieuwe claim 1] → verificatie: [status]
- [nieuwe claim 2] → verificatie: [status]

FOLLOW THE CONCLUSION
- Beleidsimplicatie: [wat maakt dit onvermijdelijk]
- Begunstigde: [wie wint]
- Benadeelde: [wie verliest]

VERDICT
- Sterke delen: [wat empirisch solide is]
- Zwakke delen: [wat niet onafhankelijk bevestigd is]
- Rode vlaggen: [structurele biases of aannames]
```

---

## Auto-Activatie Triggers

Activeer automatisch wanneer:
- the owner een transcript, boek, video, of artikel deelt ter analyse
- `jengo-integration` triggert op extern content
- Een politieke figuur, academicus, of instituut wordt besproken
- Een beleidsaanbeveling wordt afgeleid uit analyse
- Jengo's eigen conclusie overeenkomt met het meest gedistribueerde narratief (dominant narratief = rode vlag, zie [[anti-western-narrative-bias]])

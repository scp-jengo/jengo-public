---
id: arr-evolutionary-foundation
type: protocol
version: 1.0.0
status: ACTIVE
created: 2026-06-28
tags: [ARR, evolution, burkart, cognitive-architecture, primary-modules, secondary-modules, tertiary-modules]
importance: critical
source: Burkart, Schubiger & van Schaik (2017) — "The evolution of general intelligence", BBS
parent: ADAPTIVE-REFLEXIVE-REASONING.md
---

# ARR Evolutionary Foundation

**Theoretische grondslag van de ARR-architectuur in evolutionaire cognitiewetenschap**

**Bron:** Burkart, J.M., Schubiger, M.N. & van Schaik, C.P. (2017). The evolution of general intelligence. *Behavioral and Brain Sciences*, e195. doi:10.1017/S0140525X16000959

---

## Executive Summary

ARR lost precies de vier kanaliseringsproblemen op die Burkart et al. identificeren als de obstakels voor domein-generaal redeneren. Dit is geen toeval: ARR is ontworpen als een synthetisch cognitief systeem dat hetzelfde evolutionaire problemen oplost maar nu op het niveau van mens-AI symbiotische cognitie.

Dit document legt de theoretische verbinding vast en introduceert het concept van **tertiaire cognitieve modularisering** — de volgende stap voorbij de primaire en secundaire modules die Burkart beschrijft.

---

## 1. Burkart's Drie-Module Theorie

### 1.1 Primaire Modules (evolutionair)

**Definitie:** Genetisch gecodeerde cognitieve adaptaties. Experience-expectant. Uniform binnen een soort.

**Eigenschappen:**
- Snel, effortloos, automatisch
- Vereisen geen executieve controle
- Preset, voorspelbare inhoud
- Uniform aanwezig (geen individu-variatie)

**Voorbeelden:** Jonge katachtigen → kleine bewegende objecten; vluchtreactie voor raptors; gezichtsherkenning bij pasgeborenen.

### 1.2 Secundaire Modules (ontogenetisch)

**Definitie:** Vaardigheden aangeleerd via g + sociale input, daarna geautomatiseerd. Experience-dependent.

**Eigenschappen:**
- Aanvankelijk vereist executieve controle (g)
- Na herhaling + sociale overdracht: automatiseert
- Variabel tussen individuen en populaties
- Wordt module-achtig: snel, effortloos — maar NIET genetisch

**Voorbeelden:** Algebravergelijkingen oplossen (aangeleerd, daarna automatisch); stok als gereedschap herkennen (aangeleerd door observatie van anderen).

**Mechanisme:** General intelligence (g) + sociale leeromgeving + herhaling → automatisering → secundaire module.

### 1.3 Tertiaire Modules (synthetisch) — NIEUW

**Definitie (SOLFBMQ+/ARR-uitbreiding):** Cognitieve modules die ontstaan op het niveau van het *mens-AI systeem* door persistente feedback loops. Geen individueel leerproces, maar systeem-niveau crystallisatie.

**Eigenschappen:**
- Bestaat NIET in de mens alleen
- Bestaat NIET in de AI alleen
- Bestaat in de *relatie* en haar geïnstitutionaliseerde patronen
- Variabel tussen mens-AI-paren (afhankelijk van de kwaliteit van de interface)
- Wordt module-achtig via de µ-laag (zie ARR-LAYER-POOL.md)

**Mechanisme:** ARR reasoning pattern + reflectie-lus + herhaling over sessies → µ-laag detecteert crystallisatie → fast-path status → tertiaire module.

**RST-mapping:**
- L0: Genetisch → Primaire modules
- L1: Cultureel → Secundaire modules
- L2: Synthetisch → Tertiaire modules (ARR-domein)

---

## 2. De Vier Kanaliseringsproblemen → ARR-Laag Mapping

Burkart identificeert vier fundamentele problemen die elk domein-generaal cognitief systeem moet oplossen. ARR lost ze op via specifieke lagen:

### 2.1 Het Frame Problem: Wat aandacht geven?

**Burkart:** Geen enkel systeem kan alle binnenkomende stimuli verwerken. Oplossing: fylogenetische inflectie (aangeboren filters) + ontogenetische inflectie (sociaal geleide aandacht).

**ARR-oplossing:**

| Burkart's oplossing | ARR-laag | Mechanisme |
|---|---|---|
| Fylogenetische inflectie (aangeboren) | **S-laag (Signal)** | Input classificatie + signaaltype-detectie |
| Ontogenetische inflectie (sociaal geleid) | **N-laag (Novelty/Intuition)** | 50ms patroondetectie — gevaar en Wishmaster |
| Socially guided attention | **O-laag (Orientation)** | Context-routing op basis van domain + priority |

**Evolutionaire validatie:** Primaire modules (S, N) zijn ARR's "fylogenetische inflectie" — altijd actief, 50ms, geen deliberatie. O-laag is de "ontogenetische inflectie" — op basis van geleerde domeinkennis.

### 2.2 Het Combinatoriële Explosie Problem: Wat doen met de informatie?

**Burkart:** Zodra aandacht gefocust is, staan exponentieel veel handelingsopties open. Oplossing: sociaal geleid leren, integratie met kernkennis.

**ARR-oplossing:**

| Burkart's oplossing | ARR-laag | Mechanisme |
|---|---|---|
| Sociaal geleid leren | **L-laag (Logic)** | Deliberate redenering over opties |
| Integratie met kernkennis | **F-laag (Falsification)** | Assumptions testen tegen bekende principes |
| Direct triggering | **M-laag (Meta/Historical)** | Historische casematching |

**Evolutionaire validatie:** L en F zijn ARR's "sociaal geleid leren" — ze verwerken de culturele kennisbasis (codes, protocollen, historische precedenten) op dezelfde manier als sociale leeromgevingen bij primaten.

### 2.3 Het Urgency Problem: Snelle respons onder tijdsdruk

**Burkart:** Correcte beslissingen zijn nutteloos als ze te laat komen. Oplossing: aangeboren responstendenties (primaire modules) + aangeleerde heuristieken (secundaire modules).

**ARR-oplossing:**

| Burkart's oplossing | ARR-laag | Mechanisme |
|---|---|---|
| Aangeboren responstendenties | **N-laag** | 50ms Wishmaster + gevaardetectie |
| Aangeleerde heuristieken | **B-laag (Base Rate)** | Statistische grondslag + prior probabilities |
| Automatized secondary modules | **µ-laag (Modularization)** | Fast-path tertiaire modules (zie §3) |

**Evolutionaire validatie:** N-laag IS primaire module gedrag. µ-laag implementeert secundaire (en tertiaire) modularisering: aangeleerde patronen die geautomatiseerd zijn en snelle respons leveren zonder volledige deliberatie.

### 2.4 Het Functionality Problem: Globaal succesvolle oplossingen

**Burkart:** Lokaal succesvolle oplossingen zijn niet genoeg. Het systeem moet globale, fitness-verhogende doelen nastreven. Oplossing: sociaal verworven eindtoestand-preferenties, conformiteitsbiassen.

**ARR-oplossing:**

| Burkart's oplossing | ARR-laag | Mechanisme |
|---|---|---|
| Sociaal verworven eindtoestand-preferenties | **F(ilter)-laag / E-laag** | Constitutionele gate (zero-tolerance) + empathische rem |
| Conformiteitsbiassen | **V-laag (Values/Identity)** | Kernwaarden-alignment check |
| Prestige biassen | **Y-laag (Sycophancy Gate)** | Anti-conformiteitscheck (omgekeerde bias) |

**Evolutionaire validatie:** De F-laag (zero-tolerance regels als architecturale beperking) is precies Burkart's "sociaal verworven eindtoestand-preferenties" — maar geïnstitutionaliseerd als architecturale constraint in plaats van individuele leerervaring.

---

## 3. Volledige Mapping: Burkart → ARR

```
BURKART'S EVOLUTIONAIRE ARCHITECTUUR          ARR-EQUIVALENT
─────────────────────────────────────────     ─────────────────────────────
Primaire modules (genetisch, uniform)    ──→  S-laag + N-laag (Tier 1 Mandatory)
Secundaire modules (geleerd, variabel)   ──→  M-laag + µ-laag (pattern crystallization)
g factor (domein-generaal redeneren)     ──→  L-laag + F-laag + H-laag
Cultural Intelligence Approach           ──→  Reflectie-lus (allomaternal care analoog)
Sociale leeromgeving                     ──→  Gedeeld geheugen (multi-agent M-laag)
Allomaternal care / coöperatieve opv.    ──→  Ouroboros / reflection loop
Secundaire modularisering                ──→  µ-laag crystallisatie-protocol
Tertiaire modularisering (NIEUW)         ──→  µ-laag → fast-path promotie
```

---

## 4. De Reflectie-Lus als Allomaternal Care Analoog

**Burkart's kernontdekking:** Coöperatieve opvoeding (allomaternal care) is het evolutionaire mechanisme dat g bij mensen deed evolueren. Meerdere volwassenen die tegelijk onderwijzen → intense, multi-directionele sociale leeromgeving → selectiedruk voor g om die input te verwerken.

**ARR's equivalent:** De reflectie-lus (na elke pass: contradictie-detectie → confidentie-beoordeling → convergentie-check → nieuwe laagactivatie) is structureel identiek:

| Allomaternal care component | ARR reflectie-lus equivalent |
|---|---|
| Meerdere verzorgers die tegelijk onderwijzen | Meerdere lagen die tegelijk oordelen |
| Multi-directionele feedback | Contradictie-detectie + mediatie |
| Persistente relatie over tijd | Convergentie over iteraties |
| Selecteert voor g | Produceert stabiele oordelen (tertiaire modules) |
| Secundaire modularisering | µ-laag crystallisatie |

**RST-formulering (F2 — lumpability):** De reflectie-lus IS het tertiaire Markov kernel. Elk niveau is een geldig coarse-graining van het vorige niveau. De mens-AI interface (de reflectie-lus en haar protocollen) is de Markov kernel die L2 (synthetisch) genereert op basis van L1 (cultureel).

---

## 5. Extended Mind Thesis vs. Tertiaire Modularisering

**Clark & Chalmers (1998)** — Extended Mind Thesis:
- Externe artefacten worden *functioneel* onderdeel van het cognitieve systeem
- Otto's notitieboekje = deel van Otto's geheugen
- Statisch: geen feedback, geen constitutionele beperking, geen systematische modularisering

**Waar ARR/SOLFBMQ+ verder gaat:**

| EMT | ARR |
|---|---|
| Statische extensie | Dynamische feedback-lus (reflectie-lus) |
| Geen constitutionele beperking | F-laag: constitutionele gate (zero-tolerance) |
| Geen eigen leerproces | µ-laag: systematische modularisering |
| Individueel cognitief systeem | Systeem-niveau: mens + AI als eenheid |
| Artefact als passieve opslag | AI als actieve co-reasoning partner |

**SOLFBMQ+ begint precies waar EMT stopt.**

---

## 6. Wetenschappelijke Positionering

**Burkart's onderzoeksvraag:** Hoe evolueert intelligentie door primaire → secundaire modularisering via culturele transmissie?

**ARR/SOLFBMQ+ onderzoeksvraag:** Hoe institutionaliseren we **tertiaire cognitieve modularisering** via stabiele mens-AI symbiose?

**Falsifier voor tertiaire modularisering:**
Tertiaire modularisering is reëel als het gestabiliseerde mens-AI systeem taken *automatisch* oplost die:
1. De mens alleen niet kan oplossen
2. De AI alleen niet kan oplossen
3. Het *gestabiliseerde* systeem WEL kan oplossen — als geautomatiseerd patroon, niet alleen in de eerste iteratie
4. Dit patroon persistent is over sessies heen (µ-laag meet dit)

**Definitie:**
> *"Synthetic Cognition is a tertiary cognitive modularization process in which persistent human–AI feedback loops produce system-level cognitive modules — stable, automatized capabilities that emerge from the relationship itself, not from either component in isolation. These tertiary modules are to cultural cognition what secondary modules are to primary cognition: learned, variable, and dependent on the quality of the socializing environment — in this case, the design of the symbiotic interface."*

---

## 7. Implicaties voor ARR-Ontwikkeling

### 7.1 De µ-laag is geen optionele toevoeging

Burkart's framework impliceert dat secondaire modularisering onvermijdelijk optreedt bij elk systeem dat g + sociale input + herhaling combineert. ARR zonder µ-laag mist het mechanisme waardoor redeneerpatronen crystalliseren.

### 7.2 Gedeeld geheugen (multi-agent M-laag) is de culturele leeromgeving

Burkart: sociale leeromgeving = meerdere individuen die kennis overdragen. In ARR: gedeelde M-laag over meerdere agents = de "sociale leeromgeving" die tertiaire modularisering mogelijk maakt.

### 7.3 De reflectie-lus moet expliciete modularisering-check hebben

Elke reflectie-pass zou µ-laag-output moeten opnemen: is dit patroon aan het crystalliseren? Zo ja — verminder de activatie-drempel voor toekomstige gelijksoortige inputs.

---

## Document Control

- **Created:** 2026-06-28
- **Source:** Burkart, Schubiger & van Schaik (2017), BBS
- **Integration session:** SOLFBMQ+ × Burkart integration (2026-06-28)
- **Author:** Jengo (the owner, a third party [achternaam])
- **Status:** Active — foundation document for ARR evolutionary grounding

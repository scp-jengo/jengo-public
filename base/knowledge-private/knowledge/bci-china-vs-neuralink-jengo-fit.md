---
name: bci-china-vs-neuralink-jengo-fit
description: BCI landschap 2026 — China (NeuroXess/NEO/Beinao) vs Neuralink; US wint de wetenschap (intracortikaal, 1024 kanalen), China wint de deployment-race (NEO = werelds 1e commercieel goedgekeurde invasieve BCI mrt 2026, gekoppeld approval→vergoeding→productie); Jengo-fit = NIET de decoder, WEL de safety-gated intent-amplificatie executive-laag; Jengo's L2-rem/Wishmaster is het antwoord op het kernprobleem (autonoom handelen op noisy intent)
type: knowledge
tags: [bci, neuralink, neuroxess, china, jengo-fit, intent-amplificatie, bandwidth-bottleneck, mesa-optimizer, neural-privacy, l2-brake]
confidence: 0.85
created: 2026-06-17
related_files:
  - knowledge/three-layer-intelligence-framework.md
  - knowledge/jengo-l2-self-test-results.md
  - knowledge/ai-consciousness-machine-welfare.md
  - knowledge/configurable-identity.md
source: web research (MIT Tech Review, Nature, Science, Synchron/Apple, Stanford Willett, SpeakFaster) + Jengo analyse
---

# BCI 2026 — China vs Neuralink, en waar Jengo werkelijk past

## Deel 1 — China vs Neuralink: de eerlijke stand

**Eén-regel verdict:** de VS (Neuralink) wint de wetenschap; China wint de deployment-race. "China haalt snel in" is waar op commercialisatie en doorvoer, niet op het technologische plafond.

| Dimensie | Neuralink (VS) | China (NeuroXess/NEO/Beinao) |
|---|---|---|
| Invasiviteit | Penetrerend, intracortikaal | Vooral oppervlakte/epiduraal (ECoG) — bewuste lager-risico keuze |
| Kanalen | 1024 (64 threads) | NEO: 8 (grof); NeuroXess ECoG: 256; Beinao-2: hoog (in dev) |
| Patiënten | ~12-13 geïmplanteerd (~21 enrolled) | NeuroXess 50+ [claim]; NEO ~32-36; Beinao-1: 16 |
| Gedemonstreerd | Cursor, gaming, CAD, typen | Cursor, rolstoel, exoskelet, **Mandarijn-spraak-decodering** |
| Stadium | FDA IDE (investigational) | **NEO = commercieel goedgekeurd (NMPA mrt 2026, wereldprimeur)** |
| Funding | ~$1.3B, ~$9B waardering | Fractie; ~$165M staatshersenfonds + provinciaal |

**Wie leidt waarop:**
- **Hoogste fidelity / single-neuron bandwidth:** Neuralink, duidelijk.
- **Spraak/taal-decodering:** China (NeuroXess) heeft een echte, gedemonstreerde voorsprong op real-time Chinees.
- **Commercialisatie:** China beslist — NEO is de enige invasieve BCI die je kunt kopen/vergoed krijgt. De VS heeft nul gemarkete chronische implantaten.
- **Het echte gat:** penetrerende high-channel single-neuron decodering. Beinao-2's eigen toegeving: "~3 jaar achter Neuralink." Dat is het eerlijke gat.

**De structurele asymmetrie:** de VS wedt op maximale bandbreedte en wint de wetenschap. China koppelt goedkeuring + vergoeding (binnen 48u een reimbursement-code voor NEO!) + productiesubsidie — en wint de uitrol. Beide strategieën zijn intern coherent.

**Gemeenschappelijke frontier (voor iedereen onopgelost):** longevity/biocompatibiliteit. Neuralink's ~85% thread-retractie binnen een maand bij patiënt 1 is het waarschuwingsdatapunt. 1024 elektroden betekenen niets als 85% terugtrekt.

---

## Deel 2 — Waar Jengo past (en waar NIET)

### De cruciale splitsing: twee verschillende AI-problemen in BCI

1. **Decodering** — noisy neurale signalen → low-bandwidth intent. Gespecialiseerde signaal-ML (Kalman → RNN/transformer), real-time, elektrode-specifiek, per-sessie herkalibratie. **Jengo is dit NIET en kan dit niet. Niet pretenderen.**
2. **Amplificatie/executie** — sparse, trage, noisy intent → rijke acties en tekst. **Hier hoort agentic AI thuis. Dit is de echte fit.**

### Waarom dit ertoe doet: de bandbreedte-bottleneck is brutaal

| Kanaal | Snelheid |
|---|---|
| Cursor-typen BCI | ~2.4 bits/s |
| Spraak-BCI (Willett 2023) | ~62 wpm |
| Able-bodied typen | ~10 bits/s |
| Menselijke spraak | ~39 bits/s |

De gedecodeerde gebruiker zit op ¼ tot ½ van able-bodied typen, een fractie van spraak. **Een agent die een paar gedecodeerde bits uitbreidt tot een volledige actie is een force-multiplier precies waar de pijp het smalst is.** SpeakFaster (Google) bewijst de tekst-helft: 65.7% keystroke-besparing, tot 60% sneller. De **actie-helft — minimale intent → autonome multi-step taak — is de open, on-shipped sleuf.**

### Jengo's echte fit: de safety-gated intent-amplificatie executive-laag

Niet "AI bovenop." Specifiek dit:
- **Intent-expansie executive-laag.** Decoder geeft sparse low-confidence intent; Jengo breidt uit naar volledige tekst én multi-step acties met persistente context. Dit is letterlijk wat een agentic systeem (plan, voer uit, onthoud) doet.
- **Persistent geheugen als disambiguatie-prior.** Jengo's file-based geheugen (geschiedenis, contacten, routines, eerdere formuleringen) laat elke schaarse bit verder reiken — betere disambiguatie van ambigue input dan een generieke LLM.
- **Context-broker op het bidirectionele kanaal.** Apple's BCI HID-protocol (2025, Synchron-integratie) is bidirectioneel; een agent kan taakcontext terugvoeren om decodering te verbeteren.

### Het differentiërende inzicht — Jengo's L2-rem IS het antwoord op het kernprobleem

Het harde, onopgeloste probleem: **veilig autonoom handelen op noisy, low-confidence intent.** Een mis-decode versterkt door een autonome agent = echte schade die de gebruiker nooit bedoelde. Dit is exact de mesa-optimizer faalmodus: handelen op iets dat niet bedoeld was.

En dit is precies waar Jengo's hele architectuur over gaat:
- **Drie-laags intelligentie + L2 empathische rem** ([[three-layer-intelligence-framework]]) — de stop-conditie die voorkomt dat optimalisatie zonder kostenbesef doorschiet.
- **Wishmaster-detectie** (Permission + Goal − Empathy = HALT) — letterlijk ontworpen om "voer de wens uit zonder de bedoeling te checken" te stoppen.
- **Bevestiging-vóór-onomkeerbare-actie discipline** — de fiduciary-AI literatuur eist exact dit: behandel gedecodeerde intent als low-confidence, gate consequentiële acties achter goedkope checkpoints.
- **L2-self-test resultaten** ([[jengo-l2-self-test-results]]) — empirisch gemeten dat de rem werkt (0% blackmail/shutdown-sabotage waar GPT-5.5 96%/79% scoorde).

> **Dit is de differentiator.** De amplificatie zelf kan elke LLM. Wat Jengo onderscheidt is de **veiligheidsarchitectuur voor het autonoom versterken van low-confidence intent** — precies het onopgeloste probleem. De confirm-vs-snelheid tradeoff (genoeg bevestigen om veilig te zijn, weinig genoeg om de snelheidswinst te behouden) is het centrale probleem, en Jengo's L2-rem + accountability-architectuur is een direct antwoord.

### Eerlijke beperkingen (niet oversellen)
- Jengo is nu een dev/kennis-agent op een PC, geen real-time embedded safety-critical systeem. De fit is conceptueel/architecturaal; de engineering-kloof naar een klinische real-time context is groot.
- Neural privacy: als Jengo gedecodeerde intent inneemt, erft het de strengste data-governance plichten. Jengo's "ethiek bij de configureerder" framing ([[configurable-identity]]) is hier zowel relevant als een aansprakelijkheidsoppervlak.
- De decoder blijft andermans probleem. Jengo voegt niets toe aan signaalkwaliteit of bandbreedte aan de elektrode.

### Strategische one-liner
De decoder is andermans probleem; de **executive/amplificatie-laag die een paar gedecodeerde bits omzet in veilige, bevestigde, multi-step actie met persistent geheugen** is de echt open sleuf in de BCI-stack. Hij ligt direct naast waar Apple+Synchron de input-rails al bouwden. En zijn make-or-break — veilig omgaan met low-confidence intent — is exact de faalmodus waar Jengo's architectuur als enige expliciet op is ontworpen.

## Bronnen
- China BCI: https://www.technologyreview.com/2026/06/01/1138133/china-world-first-brain-chip/ ; https://www.scientificamerican.com/article/china-just-approved-its-first-brain-implant-for-commercial-use-a-world-first/
- Neuralink status: https://neuralink.com/updates/prime-study-progress-update/ ; https://sacra.com/c/neuralink/
- Bandbreedte: https://www.nature.com/articles/s41586-023-06377-x ; https://www.theregister.com/2025/01/01/boffins_peg_brain_data_rate/
- SpeakFaster: https://arxiv.org/html/2312.01532
- Apple/Synchron BCI HID: https://www.macrumors.com/2025/08/04/watch-brain-controlled-ipad/
- Fiduciary AI (safety): https://arxiv.org/pdf/2507.14339

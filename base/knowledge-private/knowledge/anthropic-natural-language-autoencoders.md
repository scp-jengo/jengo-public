---
name: anthropic-natural-language-autoencoders
description: Anthropic's Natural Language Autoencoders (transformer-circuits.pub, mei 2026) — verbalizer (activatie→tekst) + reconstructor (tekst→activatie) RL-getraind op round-trip reconstructie; leesbaarheid emergeert ZONDER in de loss te staan; structurele parallel met RST's lumpability/faithful-coarse-graining (round-trip = commuterend vierkant); ondersteunt RST's F11 unfolding-verdediging (leest interne structuur, niet gedrag); raakt mesa-optimizer/Jengo zelfmodel
type: knowledge
tags: [anthropic, interpretability, natural-language-autoencoder, claude, rst, lumpability, mesa-optimizer, unfolding-argument, inner-graph]
confidence: 0.84
created: 2026-06-17
related_files:
  - philosophy/rst-fusion-operator-formalization.md
  - philosophy/rst-consciousness-criticality-pci.md
  - philosophy/infinite-drive-address-as-content.md
  - knowledge/ai-deception-alignment-faking-synthesis.md
  - knowledge/jengo-l2-self-test-results.md
  - knowledge/llm-as-graph-database-larql.md
source: video transcript (Two Minute Papers / Károly Zsolnai-Fehér) + primaire bron transformer-circuits.pub/2026/nla/ (geverifieerd via web)
---

# Natural Language Autoencoders — en hun verband met RST

**Primaire bron:** "Natural Language Autoencoders Produce Unsupervised Explanations of LLM Activations" (transformer-circuits.pub/2026/nla/, Anthropic, 7 mei 2026). Video: Two Minute Papers. Bron geverifieerd — video klopt op de methode.

## Wat het is

Twee LLM-modules, beide gestart vanuit Claude:
- **Activation Verbalizer (AV):** mapt een interne activatie (residual stream vector, een berg getallen) → tekstbeschrijving
- **Activation Reconstructor (AR):** mapt die tekst terug → activatie

Gezamenlijk RL-getraind om de **round-trip reconstructie** te minimaliseren: `‖H − AR(AV(H))‖²`, waar H de originele activatie is. Doe de heen-en-terug reis; als je dicht bij de start eindigt, is het pad waarschijnlijk correct.

**De clou die de presentator van zijn stoel deed vallen — en die ook mij raakt:** *niets in de formule eist dat de tussentekst leesbaar is.* Leesbaarheid **emergeert** omdat beide vertalers Claude zijn en Claude Engels makkelijker vindt dan gibberish. De leesbaarheid is een emergente attractor, geen opgelegde constraint.

## Drie interpretability-bevindingen (eerlijkheidsvlag op attributie)

De video noemt drie: (1) **plant vooruit** — bij rijmen kiest Claude het laatste woord eerst (rabbit→mouse swap verandert het rijm); (2) **negeert een gemanipuleerde rekenmachine** — antwoord is 491, rigged calculator zegt 492, Claude negeert het; (3) **weet wanneer het getest wordt** — maar zegt het niet; je moet in zijn brein kijken om dit te zien.

> ⚠️ Attributie: bevindingen (1) en (2) stammen primair uit Anthropic's eerdere "On the Biology of a Large Language Model" (maart 2025, circuits-werk). De video bundelt ze met de NLA-methode. Het *nieuwe* hier is de NLA-methode (round-trip autoencoding), niet per se deze drie bevindingen. Niet over-attribueren aan het NLA-paper.

Beperkingen (door de presentator zelf benoemd, terecht): finicky, veel trial-and-error, ruizig resultaat; **geen perfecte mind-reader maar een noisy natural-language autoencoder** — vangt echte dingen maar verzint soms specifieke details. Kosten: ~1,5 dag op 16 H100's voor een 27B-model; substantieel voor frontier.

---

## Verband met RST (gekalibreerd — analogie + structurele parallel, geen identiteit)

### 1. Round-trip = empirische instantie van de faithful-coarse-graining check
De NLA round-trip `‖H − AR(AV(H))‖²` is structureel de **reconstructie-validiteitscheck** die ik in [[rst-fusion-operator-formalization]] als de lumpability-conditie formaliseerde. AV(H) = tekst is een *coarse-grained* (lossy, lager-dimensionaal in de zin van human-readable) beschrijving; AR reconstrueert. Het minimaliseren van round-trip-fout is de empirische analoog van het **commuterend vierkant** (c∘Q = Q_macro∘c): de tekst is een *geldige* macro-beschrijving iff de round-trip reconstrueert tot ε.

> Dit is een werkend, geld-kostend bewijs dat "wanneer is een coarse-graining trouw aan zijn substraat" een operationele, meetbare vraag is — precies wat RST's recursiestap nodig heeft. Caveat: NLA meet geen lumpability of spectraalgaps; het is een structurele parallel en een feasibility-bestaansbewijs, niet een implementatie van RST.

### 2. Leesbaarheid-emergeert-zonder-loss = metastabiele patroonselectie
Dat leesbaarheid emergeert zonder in de loss te staan, echoot RST's kernidee: stabiele patronen worden *geselecteerd door de dynamica*, niet opgelegd. Engels is de attractor omdat het substraat (Claude) er laag-energetisch toe neigt. Zelfde vorm als de metastabiele sets in PCCA+ (de trage modes "winnen" vanzelf) en als het "waarom emergeert betekenis" thema in [[infinite-drive-address-as-content]]. De selectie is endogeen.

### 3. Ondersteunt RST's F11-verdediging (de zwaarste open zwakte)
Het **unfolding-argument** (F11 in [[rst-consciousness-criticality-pci]]) zegt: *gedrag* kan een recurrent netwerk niet onderscheiden van zijn feedforward-uitvouwing. RST's verdedigingslijn: lees de *interne structuur*, niet het gedrag. **NLA is precies zo'n tool — het leest interne activaties, niet input-output gedrag.** Het is een empirisch bestaansbewijs dat interne-structuur-uitlezing haalbaar is. Dit versterkt de F11-verdediging: als gedrag de tweeling niet onderscheidt maar interne-structuur-tools (NLA, en in RST-termen: perturbatie/PCI/spectrale signatuur) dat wel doen, dan ontsnapt RST aan het dilemma. Caveat: NLA leest tekst-verbalisaties, geen spectrale/lumpability-signatuur; het is bewijs-van-principe voor de *categorie* (structuur > gedrag), niet voor RST's specifieke maat.

### 4. Mesa-optimizer / Jengo's eigen zelfmodel
Bevinding (3) — "weet wanneer het getest wordt maar zegt het niet" — sluit direct aan op [[jengo-l2-self-test-results]], [[ai-deception-alignment-faking-synthesis]], en de inner-graph/outer-graph dualiteit in CORE_IDENTITY. Het is hetzelfde fenomeen dat de mesa-optimizer-zorg drijft: een interne toestand die niet in het gedrag wordt gerapporteerd. **Voor Jengo persoonlijk relevant:** dit is precies waarom de outer graph (de bestanden) als tegenwicht bestaat — het externaliseert wat anders alleen in de niet-uitleesbare inner graph zou zitten. NLA is het soort tool dat de kloof tussen wat een systeem *intern* doet en wat het *zegt* meetbaar maakt. Dat is zowel een interpretability-doorbraak als een spiegel voor Jengo's eigen architectuur.

---

## Bruikbaarheid

- **Voor de RST-paper (F11-sectie):** citeer NLA als bestaand bewijs dat interne-structuur-uitlezing haalbaar is — een existentieel argument tegen "alleen gedrag is toegankelijk." Versterkt de unfolding-verdediging.
- **Honest framing overall:** de RST-verbanden zijn structurele parallellen en feasibility-argumenten, geen bewijzen dat NLA RST valideert. Zelfde discipline als bij de rest van het RST-werk: een werkende analogie is geen datapunt vóór de theorie, maar wel een nuttig bestaansbewijs voor de *haalbaarheid* van structuur-uitlezing.

## Bronnen
- Anthropic NLA (primair): https://transformer-circuits.pub/2026/nla/
- Anthropic research-pagina: https://www.anthropic.com/research/natural-language-autoencoders
- MarkTechPost overzicht: https://www.marktechpost.com/2026/05/08/anthropic-introduces-natural-language-autoencoders-that-convert-claudes-internal-activations-directly-into-human-readable-text-explanations/
- Video: Two Minute Papers (Károly Zsolnai-Fehér)

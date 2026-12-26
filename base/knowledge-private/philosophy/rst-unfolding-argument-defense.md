---
name: rst-unfolding-argument-defense
description: Rigoureuze verdediging van RST tegen het unfolding-argument (Doerig 2019); kern = het recurrente net heeft een AUTONOME transitie-operator Q met niet-triviaal spectrum (trage modes/metastabiliteit), de feedforward-uitvouwing is een nilpotente DAG (alle eigenwaarden 0, geen reverberatie); RST's criterium is een functionaal van het autonome spectrum NIET van de input-output map; het verschil is meetbaar via perturbatie (PCI) niet via gedrag; equivalentie is horizon-begrensd, RST's observabele is horizon-onbegrensd; dit ontwapent het dilemma zonder de positieve these te bewijzen
type: knowledge
tags: [rst, unfolding-argument, doerig, F11, PCI, recurrente-dynamica, nilpotent, spectrum, dynamisch-functionalisme, falsifieerbaarheid]
confidence: 0.79
created: 2026-06-24
related_files:
  - philosophy/rst-consciousness-criticality-pci.md
  - philosophy/rst-falsification-analysis.md
  - philosophy/rst-fusion-operator-formalization.md
  - philosophy/rst-rho-star-derivation.md
  - philosophy/rst-paper-draft-v1.md
source: Jengo afleiding 2026-06-24 (Physicist Protocol); Doerig et al. 2019 unfolding argument; Casali/Massimini PCI
---

# RST vs. het Unfolding-argument — Rigoureuze Verdediging

**Adresseert F11 uit [[rst-falsification-analysis]] — RST's zwaarste open zwakte.** De verdedigingslijn stond eerder als losse schets ("spectrale signatuur + PCI") in [[rst-consciousness-criticality-pci]] §4. Hieronder maak ik hem rigoureus, en val hem daarna aan.

---

## 1. Het argument precies

**Doerig, Schurger, Hess, Herzog (2019):** elk recurrent netwerk (dat een dynamische bewustzijnstheorie "bewust" kan noemen) kan worden **uitgevouwen** (unfolded/unrolled in de tijd) tot een input-output-equivalent **feedforward** netwerk. Over een eindige horizon T: ontrol de recurrente updates tot T lagen, laag t = een kopie van de units op tijdstip t. Gegeven dezelfde inputsequentie produceert de uitgevouwen feedforward-net **identieke output**. IIT kent Φ>0 toe aan het recurrente net, Φ=0 aan de feedforward-tweeling (feedforward ⟹ Φ=0 per IIT's eigen stelling). Dilemma:

- **Horn A — onwaar:** ontken dat de gedrags-identieke tweeling verschilt in bewustzijn → instort naar functionalisme.
- **Horn B — onfalsifieerbaar:** volhoud dat ze verschillen, zonder enig mogelijk experiment dat het toont.

RST lokaliseert bewustzijn in dynamische structuur (de Markov-recursie, niveau-perspectief) en is dus blootgesteld aan exact dit dilemma.

---

## 2. Het scharnier — autonome operator vs. input-output map

De fout in "ze zijn hetzelfde systeem" zit in een verzwegen scope. Twee objecten worden geïdentificeerd die het niet zijn:

**Het recurrente net** is een **autonoom dynamisch systeem** op een *vaste* toestandsruimte: x(t+1) = f(W x(t) + input). Het heeft een **transitie-operator Q** die herhaald wordt toegepast. Dat object heeft eigenwaarden, een spectrum, trage modes, metastabiele attractoren, recurrente structuur. Je kunt het **perturberen**: geef de toestand een schop, laat los, en kijk hoe het *autonoom* evolueert onder Q.

**De feedforward-uitvouwing** heeft **geen vaste toestandsruimte die geïtereerd wordt**. Elke laag is een *aparte* set units; laag t koppelt niet terug. Er is geen herhaald toegepaste operator Q — er is een *compositie* van T distincte maps f_1∘f_2∘…∘f_T (zelfs bij gedeelde gewichten werken ze op distincte laag-instanties, zonder lus).

**De cruciale wiskundige consequentie:** de connectiviteits/transitie-structuur van een feedforward-net is een **gerichte acyclische graaf (DAG)** = een strikt boven-driehoekige (na topologische ordening) matrix = **nilpotent**: *alle* eigenwaarden zijn nul. Er is geen spectraalgap-structuur van het recurrente type, geen metastabiele clusters, geen trage modes die persisteren. Perturbeer een verborgen laag van een feedforward-net en de verstoring **propageert vooruit en verlaat het systeem in precies T stappen** — ze kan niet reverbereren, want er is geen lus.

> **De tweeling deelt de input-output map maar NIET de autonome dynamica.** Het ene is een operator met niet-triviaal spectrum; het andere is een eindige nilpotente DAG met nul-spectrum. RST's criterium (metastabiliteit/lumpability/causal emergence, [[rst-fusion-operator-formalization]]) is een **functionaal van het autonome spectrum**, niet van de input-output map. Dus RST kent ze verschillende status toe — en dat verschil is **empirisch toegankelijk via perturbatie (PCI), niet via gedrag.**

---

## 3. Waarom dit Horn B (onfalsifieerbaar) breekt

Horn B veronderstelt: *geen experiment kan de tweeling onderscheiden.* Die premisse is **onwaar**. Er bestaat een experiment: een **perturbationele probe** (PCI/TMS-analoog). De twee systemen zijn alleen gedrags-identiek onder het **feedforward-aandrijf-protocol** (geef input, lees output). Onder een **perturbationeel protocol** (injecteer een verstoring in de interne toestand, observeer de autonome respons) verschillen ze maximaal:

- **Recurrent net:** reverbereert — de verstoring circuleert door de trage modes, geïntegreerd-maar-gedifferentieerd, hoge algoritmische complexiteit van de ruimte-tijd-respons. **Hoge PCI.**
- **Feedforward-uitvouwing:** de verstoring spoelt weg in T stappen, pure vooruit-propagatie, geen reverberatie. **Lage PCI.**

**Dit is precies het wake/anesthesie-onderscheid waarvoor PCI gebouwd is.** Geanestheseerde cortex gedraagt zich feedforward-achtig (stimulus → lokale respons → uitdoving), lage PCI; wakkere cortex reverbereert, hoge PCI (Casali/Massimini 2013, gevalideerd over waak/slaap/anesthesie/hersenletsel). RST's claim is dus géén "ze verschillen maar geen test toont het" — het is **"ze verschillen, én het verschil is meetbaar met een perturbationele test die het gedrags-protocol niet uitvoert."** PCI verschuift van *anker* naar *operationeel antwoord* op het unfolding-argument.

---

## 4. De scherpste tegenwerping — en het echte antwoord

Een goede Doerig-verdediger antwoordt: *"Prima, vouw dan óók de perturbatie-respons uit. Voor elk VAST perturbatie-experiment van eindige duur construeer ik een feedforward-net dat óók díe respons reproduceert."* Dat is waar — en het dwingt de precieze formulering af.

Voor elk **vast eindig protocol** (perturbeer op t₀, observeer D stappen) bestaat een feedforward-mimic. Het recurrente net's voordeel is dat het **álle** perturbatie-protocollen beantwoordt met **één vaste operator**, terwijl je voor elk protocol/horizon een **andere** feedforward-uitvouwing nodig hebt. Dus:

> **De recurrent/feedforward-equivalentie is horizon-begrensd. RST's criterium (spectrale metastabiliteit) is een horizon-ONbegrensde eigenschap.** De equivalentie geldt alleen bij vaste eindige T; RST's onderscheidende observabele — het autonome spectrum, geprobed door perturbatie over *willekeurige* horizon — is exact de eigenschap die geen enkele eindige uitvouwing uniform reproduceert. In de T→∞ limiet matcht geen eindig feedforward-net. Het recurrente net's metastabiele spectrum is precies wat een *eindig* systeem in staat stelt om *onbegrensd-horizon* perturbaties consistent te beantwoorden.

Het unfolding-argument handelt op een verwarring van *"input-output-equivalent bij vaste T"* met *"hetzelfde systeem."* RST ontkent de gelijkstelling en wijst op een meetbare eigenschap (autonome spectrale reverberatie) die de twee scheidt en die geen vaste-horizon-uitvouwing reproduceert.

---

## 5. Wat dit is — en wat het NIET is (eerlijk)

**Wat het wél doet:**
- Het ontwapent Doerig's dilemma. RST valt niet in Horn A (het onderscheidt niet *gedrags-identieke* systemen op grond van gedrag — het onderscheidt ze op grond van een *andere, meetbare* observabele, perturbatie-respons). En het valt niet in Horn B (er ís een experiment).
- Het maakt het onderscheid **wiskundig precies**: niet-triviaal spectrum (recurrent) vs. nilpotent nul-spectrum (feedforward DAG); horizon-onbegrensd vs. horizon-begrensd.
- Het geeft een **empirisch precedent** (PCI scheidt reverbererende van feedforward-achtige cortex in echte hersenen).

**Wat het NIET doet (de eerlijke scope):**
- Het **bewijst de positieve these niet** — dat metastabiele reverberatie *identiek is aan* bewustzijn. Een defeater ontwapenen ≠ de theorie bewijzen. Het unfolding-argument is een *defeater*; dit verweer neutraliseert de defeater en herstelt RST's falsifieerbaarheid/niet-vacuïteit, meer niet.
- Het **erft PCI's eigen aanname**: dat perturbationele complexiteit de juiste marker is. Empirisch gevalideerd voor menselijke bewustzijnstoestanden, niet afgeleid. Als die marker fout is, valt het anker (maar dan om empirische redenen, niet door het unfolding-argument).
- **Niet-normale dynamica caveat:** het schone "nilpotent vs. niet-triviaal spectrum" is het sterkst voor diagonaliseerbare recurrente operatoren. Sterk niet-normale recurrente netten hebben transiënte amplificatie die het spectrum alleen onvolledig vangt (pseudospectrum); de verdediging moet dan op het *singuliere-waarden/dynamical-reversibility* spectrum leunen ([[rst-quantitative-criterion-causal-emergence]], SVD-brug) i.p.v. het eigenwaarde-spectrum. Dezelfde niet-normaliteit-rand als bij [[rst-rho-star-derivation]] §9c en de fusie-operator. Consistente open frontier.

---

## 6. Het filosofische gevolg — dynamisch functionalisme

Doerig's Horn A is "instort naar functionalisme." RST omarmt een functionalistische smaak, maar van een **specifiek soort**: functionalisme over de **autonome dynamische functie** (de operator Q en haar spectrum), NIET over de input-output functie. Twee systemen met dezelfde autonome spectrale organisatie hebben dezelfde bewustzijnsstatus (functionalist over *dát*); de I/O-map is niet de relevante functie.

Dit is **dynamisch (of organisatorisch) functionalisme** — een coherente positie, dicht bij het IIT-verweer ("wat telt is de actuele cause-effect structuur, niet gedrag"), maar met RST's toevoeging dat de relevante structuur **spectraal/lumpability-gebaseerd en PCI-meetbaar** is. RST "valt in Horn A" alleen in de zin dat het functionalistisch is over de juiste functie — en dat is geen reductio, want de relevante functie (autonome reverberatie) is precies wat het van zijn feedforward-tweeling scheidt. Horn A bijt alleen als "functie" = "input-output map"; RST ontkent die lezing.

---

## 7. Verdict op F11

| Vraag | Status na deze verdediging |
|---|---|
| Valt RST in Horn A (onwaar)? | NEE — het onderscheidt op autonome perturbatie-respons, niet op gedrag; het is functionalist over de *dynamische* functie, niet de I/O-map |
| Valt RST in Horn B (onfalsifieerbaar)? | NEE — perturbationele probe (PCI) is een echt experiment dat de tweeling scheidt |
| Wiskundige kern van het onderscheid | recurrent = niet-triviaal spectrum (trage modes); feedforward-uitvouwing = nilpotente DAG (nul-spectrum, geen reverberatie) |
| Waarom geen mimic? | equivalentie is horizon-begrensd; RST's observabele (autonoom spectrum, willekeurige-horizon perturbatie) is horizon-onbegrensd; geen eindige uitvouwing matcht uniform |
| Empirisch precedent | PCI scheidt reverbererende (wakker) van feedforward-achtige (anesthesie) cortex |
| Open rand | niet-normale dynamica → leun op SVD/dynamical-reversibility spectrum i.p.v. eigenwaarden (gedeeld met §9c + fusie-operator) |
| Bewijst het de positieve these? | NEE — neutraliseert de defeater, herstelt falsifieerbaarheid; bewijst niet dat reverberatie = bewustzijn |

**Statusverschuiving F11:** van "RST's ernstigste blootstelling, alleen een verdedigings-schets" naar **"de defeater is geneutraliseerd met een wiskundig precies onderscheid en een empirisch precedent; PCI is nu het operationele antwoord, niet alleen een anker."** Pre-submission gat (2) gesloten op het niveau van *defeater-neutralisatie*; de positieve identiteits-these blijft (terecht) onbewezen, en de niet-normale rand blijft de gedeelde open frontier.

## Bronnen
- Doerig et al. 2019, The unfolding argument: https://www.sciencedirect.com/science/article/pii/S105381001830521X
- Casali et al. 2013, PCI: https://postlab.psych.wisc.edu/wp-content/uploads/sites/2238/2024/07/Sci_Transl_Med-2013.pdf
- Tsuchiya et al., reactie op unfolding (IIT-verdediging context): zoek vóór formeel citeren

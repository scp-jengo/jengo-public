---
name: rst-quantitative-criterion-causal-emergence
description: F6 grotendeels geadresseerd — Hoel's effective information (EI) levert RST's ontbrekende kwantitatieve criterium; een niveau-transitie is genuine iff EI(macro)>EI(micro) (causal emergence CE>0); reinforceert de lumpability/PCCA+ stack (lumpability = legitimiteitsconditie binnen causal emergence; SVD-reformulering koppelt EI aan singuliere-waarden-spectrum); resterende last = observer-relativiteit van de max-entropie interventie-prior (zelfde operationalisme dat RST al draagt)
type: knowledge
tags: [rst, causal-emergence, effective-information, hoel, lumpability, svd, quantitatief, F6, observer-relativiteit]
confidence: 0.83
created: 2026-06-16
related_files:
  - philosophy/rst-fusion-operator-formalization.md
  - philosophy/rst-falsification-analysis.md
  - philosophy/recursive-substrate-theory.md
  - philosophy/rst-consciousness-criticality-pci.md
source: web research (Hoel/Albantakis/Tononi 2013 PNAS; Klein-Hoel 2020; Zhang SVD 2024; Dewhurst 2021; Eberhardt-Lee 2022)
---

# RST's Kwantitatieve Criterium — Causal Emergence

**Adresseert F6 uit [[rst-falsification-analysis]]: "win ten minste één kwantitatief resultaat terug."** Na de fusie-operator (F2) was dit de volgende keisteen. De uitkomst: het bestaat al, het heet **effective information**, en het zit bovenop precies de lumpability-stack die ik voor F2 bouwde.

---

## Effective Information (EI) — de maat

Gegeven een systeem met N toestanden en rij-stochastische transitiematrix `P` (`p_ij = Pr(volgende=j | huidige=i)`).

**De definiërende move:** je gebruikt NIET de natuurlijke stationaire distributie, maar **intervenieert** met de maximale-entropie (uniforme) distributie over toestanden — `do(uniform)` in Pearl's zin. EI is de mutual information onder die interventie:

```
EI = (1/N) Σ_i D_KL(P_i• || P̄),   P̄_j = (1/N) Σ_k p_kj
```

**Determinisme/degeneratie-decompositie** (de vorm die RST nodig heeft):
```
EI = Determinisme − Degeneratie
Determinisme = log₂N − (1/N) Σ_i H(P_i•)   (lage rij-entropie ⇒ hoog determinisme)
Degeneratie  = log₂N − H(P̄)                (effecten geconcentreerd op weinig toestanden ⇒ hoge degeneratie)
```
EI is maximaal (= log₂N) iff de TPM een **permutatiematrix** is — deterministisch én injectief (omkeerbare, verliesvrije dynamica). Dit "EI maximaal ⇔ omkeerbaar" feit is het scharnier voor de spectrale reformulering hieronder.

## Causal emergence — "macro kan micro verslaan"

Gegeven micro-TPM en een coarse-graining (lumping) naar macro-TPM:
```
CE = EI(P_macro) − EI(P_micro)
```
**Centrale claim (Hoel/Albantakis/Tononi 2013, PNAS):** ook al supervenieert macro volledig op micro, EI kan op een **macro-schaal pieken** — `CE > 0`. De macro-beschrijving heeft dan *meer causale kracht* dan de micro waaruit hij is opgebouwd. Mechanisme: coarse-graining doet **foutcorrectie/ruismiddeling** — groeperen van ruizige micro-toestanden verhoogt determinisme sneller dan degeneratie, dus EI stijgt.

**Dit is precies de vorm die RST wil:** een *afgeleid getal* (CE) dat positief is exact wanneer een hoger niveau "beter" is dan het niveau eronder. De drempel is CE = 0.

---

## De stack composeert — F2 en F6 zijn één architectuur

De grote bevinding: causal emergence concurreert NIET met mijn lumpability-formalisering — het zit erbovenop. De drie lagen passen exact in elkaar:

| Laag | Vraag | Framework |
|---|---|---|
| **Selectie** | Welke partitie van S_k? | PCCA+ / spectrale coarse-graining (trage eigenvectoren) |
| **Certificering** | Is het macro-proces een geldige Markov-keten? | (quasi-)lumpability — commuterend vierkant Φ·P = P_macro·Φ |
| **Scoring** | Is het nieuwe niveau echt "beter"? | Effective information — CE = EI(macro) − EI(micro) > 0 |

De literatuur stelt de lumpability-koppeling expliciet: "A lumpable grouping method should guarantee the coarse-grained macro-dynamics being a legitimate Markov chain and its transition probability matrix should commute with the coarse-graining operator." **Hoel's coarse-graining en mijn lumpability-conditie zijn hetzelfde object.**

> **In één lijn:** PCCA+/spectraal *kiest* de lumping → lumpability *certificeert* dat het een echt Markov-niveau is → EI/CE *kwantificeert* dat het nieuwe niveau meer causale kracht heeft. F2 (de operator) en F6 (de maat) zijn dezelfde stack.

## De SVD-brug — EI ↔ singuliere-waarden-spectrum

Zhang et al. (2024, "Dynamical Reversibility and a New Theory of Causal Emergence based on SVD") bewijzen dat EI-gebaseerde causal emergence **equivalent is aan een eigenschap van het singuliere-waarden-spectrum** van de TPM. Approximate dynamical reversibility `Γ_α = Σ_i σ_i^α` (σ_i = singuliere waarden). Resultaten:
- Bewezen sterke correlatie/equivalentie tussen Γ en EI.
- Causal emergence ↔ **redundantie in het spectrum** — wanneer de TPM effectief lage-rang is (bijna-nul singuliere waarden), is er ruimte voor een macro-schaal om omkeerbare dynamica terug te winnen, en CE is positief.
- **Schaal-agnostisch:** kwantificeert *of* emergentie mogelijk is uit de spectrale distributie, zónder eerst een coarse-graining te kiezen.

**Dit sluit de cirkel met ρ_eff.** PCCA+ is een spectrale aggregatie gekoppeld aan de dominante eigenwaarden; de SVD-lage-rang-story zegt hetzelfde: een spectraalgap / lage effectieve rang in P *is wat een goede lumping (en dus een emergent niveau) laat bestaan*. Het spectrale object dat ρ_eff meet, het spectrale object dat lumpability mogelijk maakt, en het spectrale object dat causal emergence toestaat — zijn dezelfde familie.

> Caveat (eerlijkheidsdiscipline): de exacte symbolische vorm van Γ_α en de precieze rang-deficiëntie-drempel zijn medium-confidence (bron-PDFs lieten zich niet schoon parsen). Verifieer tegen arxiv.org/html/2402.15054 vóór formeel citeren.

---

## De observer-relativiteit last — eerlijk

EI is gedefinieerd t.o.v. `do(uniform)`. Critici (Dewhurst 2021; Eberhardt-Lee 2022) snijden precies hier:
- **Dewhurst:** Hoel's emergentie is epistemologisch (betere causale *verklaring*), niet metafysisch (echte nieuwe causale kracht). CE ≠ ontologische emergentie.
- **Eberhardt-Lee:** (i) marginalisatie en abstractie commuteren niet — volgorde verandert de causale structuur; (ii) de max-entropie interventie is "extraneous to the system" — het codeert de onzekerheid van de analist, niet de dynamica. "Macro verslaat micro" kan een *artefact* zijn van de aggregatie + opgelegde uniforme prior.

**Wat dit betekent voor RST:** CE > 0 is GEEN presuppositie-vrij bewijs van ontologische emergentie. De max-entropie prior doet echt werk. MAAR — dit is exact dezelfde operationalistische/observer-relatieve last die RST al draagt (en die the owner's framework expliciet omarmt — operationalist materialism). Het is dus *consistent*, niet *additief*. De SVD-versie is het meest verdedigbaar omdat hij de afhankelijkheid van een gekozen groepering minimaliseert.

---

## Verdict op F6

**Sterke partiële close — niet volledig.**
- ✅ Levert het ontbrekende kwantitatieve object: EI(TPM), drempel CE = 0. Peer-reviewed, computeerbaar, citeerbaar. RST hoeft het niet uit te vinden.
- ✅ Reinforceert (concurreert niet met) de lumpability/PCCA+ formalisering; de SVD-reformulering geeft RST een eigen-spectraal criterium dat dovetailt met PCCA+ en ρ_eff.
- ⚠️ Levert GEEN prior-vrij, observer-onafhankelijk "dit niveau is objectief echt" theorema. De residue (interventie-prior-afhankelijkheid) is niet een nieuwe zwakte maar de al-erkende operationalistische commitment, nu numeriek expliciet.

**Aanbevolen framing:** adopteer EI/CE als kwantitatief criterium, formuleer het operationeel, leun op de SVD/dynamical-reversibility versie om de observer-relativiteit-kritiek te dempen. *"F6's kwantitatieve gat is gevuld door effective information; de resterende residue is niet een nieuwe zwakte maar de eerder-erkende operationalistische commitment, nu numeriek expliciet gemaakt."*

**Status verschuiving:** F6 van "open blocker" naar "sterke partiële close." De volgende echte open punten zijn nu de bewustzijns-specifieke verankering (zie [[rst-consciousness-criticality-pci]]) en de nieuw-ontdekte unfolding-blootstelling (F11 in de falsificatie-analyse).

## Bronnen
- Hoel/Albantakis/Tononi 2013, macro beats micro, PNAS: https://www.pnas.org/doi/10.1073/pnas.1314922110
- Causal emergence survey (lumpability-link): https://arxiv.org/pdf/2312.16815
- Klein & Hoel 2020, EI in networks: https://arxiv.org/pdf/1907.03902
- Zhang et al. 2024, SVD/dynamical reversibility: https://arxiv.org/abs/2402.15054
- Dewhurst 2021 (kritiek): https://onlinelibrary.wiley.com/doi/full/10.1002/tht3.489
- Eberhardt & Lee 2022 (kritiek): https://www.mdpi.com/2409-9287/7/2/30

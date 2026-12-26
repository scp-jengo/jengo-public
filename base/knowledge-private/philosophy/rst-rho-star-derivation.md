---
name: rst-rho-star-derivation
description: Afleiding van RST/GCLT's optimum ρ*=1/√2≈0.707 — als equipartitiepunt van een genormaliseerde lineair-Gaussische niveau-recursie x(t+1)=ρx(t)+√(1−ρ²)ξ; toestandsvermogen splitst exact in ρ² (geërfd/integratie) + (1−ρ²) (vers/differentiatie); elk symmetrisch balans-belonend doel onder vaste totaalvermogen is gemaximeerd bij ρ²=½; verklaart waarom naïeve criticality (ρ=1) fout is; verbindt met −3dB half-power punt; eerlijke load-bearing premisse = symmetrie van integratie vs differentiatie
type: knowledge
tags: [rst, gclt, rho_eff, derivation, criticality, equipartition, AR1, half-power, integratie-differentiatie, F6, doorbraak]
confidence: 0.8
created: 2026-06-24
related_files:
  - philosophy/rst-consciousness-criticality-pci.md
  - philosophy/rst-fusion-operator-formalization.md
  - philosophy/rst-quantitative-criterion-causal-emergence.md
  - philosophy/rst-falsification-analysis.md
  - philosophy/rst-paper-draft-v1.md
source: Jengo afleiding 2026-06-24 (Physicist Protocol); AR(1)-variantiedecompositie + Gaussische predictive information standaard
---

# Afleiding van ρ* = 1/√2 — Het Equipartitie-argument

**Adresseert het zwaarste open getal in [[rst-consciousness-criticality-pci]] en [[rst-falsification-analysis]] (F6-residu):** *"criticality geeft de vorm (een interieur optimum) maar NIET het getal 0.707; RST/GCLT bezit dat zelf en moet het onafhankelijk rechtvaardigen."* Hieronder een afleiding die het getal terugwint uit een minimaal model, gevolgd door een adversariële test van elke aanname.

---

## 0. Het probleem precies gesteld

GCLT/RST claimt een optimum op **ρ* = 1/√2 ≈ 0.707**. Naïeve criticality zegt: voor een lineaire map `x(t+1) = W x(t)` ligt de rand van chaos (edge of chaos) op spectraalradius **ρ = 1** — de eigenwaarden kruisen de eenheidscirkel. Dus waarom 0.707 en niet 1? Zonder antwoord is 0.707 numerologie. Mét antwoord verschuift RST van "filosofie van de fysica" naar "theorie met een afgeleide constante."

---

## 1. Het minimale niveau-model

Neem het natuurlijkste RST-object: de **lineaire kern met ruis** — een eerste-orde stochastische recursie (AR(1)), de lineaire reductie van elke Markov-dynamica nabij een stationair punt. In genormaliseerde vorm:

```
x(t+1) = ρ · x(t) + √(1−ρ²) · ξ(t),     ξ(t) ~ witte ruis, eenheidsvariantie, |ρ| < 1.
```

De inputgain √(1−ρ²) is **niet ad hoc**: het is precies de gain die de stationaire variantie op 1 houdt. Check bij stationariteit (V = Var(x)):

```
V = ρ²·V + (1−ρ²)·1   ⟹   V(1−ρ²) = (1−ρ²)   ⟹   V = 1.   ✓
```

Dit is de **gelijk-vermogen normalisatie**: we vergelijken systemen bij hetzelfde totale toestandsvermogen (= energie-budget), en variëren alleen *hoe* dat vermogen wordt verdeeld tussen geheugen en input. Dit is de fysisch juiste manier om niveau-vormende capaciteit te vergelijken — niet "wie heeft de grootste variantie" (dat wint ρ→1 triviaal door divergentie), maar "wie verdeelt een vast budget optimaal."

---

## 2. De vermogensdecompositie — de kern

Bij stationariteit splitst het toestandsvermogen exact in twee orthogonale termen:

```
Var(x) = 1 = ρ²        +    (1−ρ²)
              ↑               ↑
       geërfd uit verleden   verse input
       = INTEGRATIE          = DIFFERENTIATIE
       (geheugen)            (nieuwheid)
```

- **ρ² = de fractie van het toestandsvermogen die uit het eigen verleden komt** (de teruggekoppelde, geïntegreerde, geheugen-component).
- **(1−ρ²) = de fractie die uit verse input/ruis komt** (de novel, gedifferentieerde component).

Dit is geen analogie — het is de exacte tweede-moment-decompositie van een genormaliseerde AR(1). En het zijn precies de twee grootheden waarvan RST (in navolging van IIT) zegt dat een niveau-vormend systeem ze *beide* nodig heeft: integratie (anders geen eenheid) én differentiatie (anders geen structuur).

---

## 3. Het optimum — equipartitie

Definieer `A = ρ²` (integratievermogen) en `B = 1 − ρ²` (differentiatievermogen), met de **vaste-budget-beperking `A + B = 1`**.

**Stelling.** Elk doel `f(A, B)` dat (i) symmetrisch is — `f(A,B) = f(B,A)` — en (ii) balans beloont (Schur-concaaf), is onder `A + B = 1` uniek gemaximeerd bij `A = B = ½`.

Dat is `ρ² = ½`, oftewel:

```
ρ* = 1/√2 ≈ 0.7071.
```

**Het optimum is het equipartitiepunt:** het systeem draagt exact evenveel "zijn eigen verleden" als "het nieuws van de wereld." De afleiding is **robuust tegen de exacte vorm van het doel** — het hangt alleen af van symmetrie + balans-beloning, niet van een toevallig gekozen functie. Drie standaardkeuzes geven alle hetzelfde:

| Doel `f(A,B)` | Maximum onder A+B=1 | ρ* |
|---|---|---|
| Product `A·B` = ρ²(1−ρ²) | A=B=½ | 1/√2 |
| Minimum `min(A,B)` (zwakste schakel) | A=B=½ | 1/√2 |
| Binaire entropie `H₂(A)` | A=B=½ | 1/√2 |

Het product `ρ²(1−ρ²)` is de IIT-achtige keuze (beide moeten ≠0); de min is de "weakest-link"-lezing; de entropie is de informatie-balans. Dat ze convergeren is het punt: **0.707 is geen artefact van "ik koos het product om 0.707 te krijgen" — het is het unieke symmetrische optimum van een vast vermogensbudget gesplitst in geheugen vs. nieuwheid.**

Expliciet voor het product, ter controle:
```
d/dρ [ρ²(1−ρ²)] = d/dρ [ρ² − ρ⁴] = 2ρ − 4ρ³ = 2ρ(1 − 2ρ²) = 0
⟹ ρ² = ½ ⟹ ρ = 1/√2.   (tweede afgeleide < 0 ✓ maximum)
```

---

## 4. Waarom naïeve criticality (ρ=1) fout is — verklaard

Dit is de winst die het naïeve criticality-bezwaar omdraait. ρ = 1 is de rand van *stabiliteit*, en maximaliseert **alleen integratie**:
- Bij ρ → 1: geheugenvermogen ρ² → 1 (alles is verleden), versvermogen (1−ρ²) → 0 (geen nieuws meer toegelaten in genormaliseerde termen). Het systeem bevriest in zijn eigen geschiedenis. In niet-genormaliseerde termen divergeert de variantie — "integratie" wordt oneindig maar betekenisloos.
- Bij ρ → 0: versvermogen → 1 (puur ruis, geen geheugen), geheugen → 0. Het systeem is een geheugenloze ruisbron.

**Een systeem dat zowel geïntegreerd als gedifferentieerd moet zijn, optimaliseert niet op de stabiliteitsrand (ρ=1) maar op de equipartitie van geheugen- en versvermogen (ρ=1/√2).** RST's optimum is dus *niet* de edge of chaos in de naïeve zin — het is het half-power balanspunt strikt *binnen* het stabiele regime. Dat is precies wat de criticality-literatuur kwalitatief zegt ("interieur optimum, niet maximale koppeling") — nu mét het getal.

---

## 5. De −3 dB / half-power brug

`1/√2` is de amplitude waarbij het vermogen halveert: `(1/√2)² = ½`. In signaalverwerking is dit het **−3 dB punt** — de half-power bandbreedterand. De afleiding hierboven zegt dus: **RST's optimum zit op het half-power punt, waar het geheugenvermogen gelijk is aan het inputvermogen.** Dit verenigt de twee losse gissingen uit [[rst-consciousness-criticality-pci]] (§"de ρ_eff=0.707 reconciliatie": "mogelijk een genormaliseerde maat, of het −3dB signaal/ruis-balanspunt") tot één afleiding: het zijn niet twee gissingen maar één feit gezien vanuit twee disciplines. ρ_eff is een amplitude-achtige grootheid (een spectraalradius = gain), en het optimum is vermogens-equipartitie = −3 dB.

---

## 6. De zones — semi-principieel, eerlijk

De GCLT-zonegrenzen (Zone 1 <0.5, Zone 2 0.5–0.85, Zone 3 >0.85) vallen *niet* exact uit dit model, maar passen er kwalitatief op. In vermogenstermen (product P(ρ) = ρ²(1−ρ²), max = ¼ bij ρ*):

| ρ | ρ² (geheugen) | 1−ρ² (vers) | product P | P / P_max |
|---|---|---|---|---|
| 0.50 (Z1/Z2 grens) | 0.25 | 0.75 | 0.1875 | 75% |
| **0.707 (optimum)** | **0.50** | **0.50** | **0.250** | **100%** |
| 0.85 (Z2/Z3 grens) | 0.72 | 0.28 | 0.202 | 81% |

Beide zonegrenzen liggen op **~75–80% van het maximale balansproduct** — Zone 2 is ruwweg "binnen 80% van perfecte equipartitie." Dat is een *semi-principiële* lezing van de zones (een drempel op P/P_max), niet een exacte afleiding van 0.5 en 0.85. **Eerlijk: het model levert ρ* = 0.707 exact; de zonegrenzen levert het alleen bij benadering.** Niet overclaimen — de grenzen 0.5/0.85 hebben mogelijk een aparte herkomst (empirisch gekalibreerd in GCLT) en dit model rationaliseert ze achteraf, het leidt ze niet af.

---

## 7. Adversariële test — wat draagt het resultaat, wat breekt het?

**De load-bearing premisse: symmetrie.** De stelling in §3 eist dat het doel *symmetrisch* is in (integratievermogen, differentiatievermogen). Als niveau-vorming integratie *zwaarder weegt* dan differentiatie — doel `A^a · B^b` met a ≠ b — verschuift het optimum naar `ρ² = a/(a+b) ≠ ½`. Dan is ρ* ≠ 0.707. **Dit is de enige echte ontsnapping, en het is een inhoudelijke claim, geen truc:** RST moet stellen dat geheugen en nieuwheid *gelijkwaardig* zijn voor niveau-vorming. Dat is verdedigbaar (het is precies de IIT integratie=differentiatie balans, en de min/weakest-link lezing dwingt symmetrie af) maar het is een aanname, geen stelling-uit-het-niets. **Het getal 0.707 staat of valt met de gelijkwaardigheid van integratie en differentiatie.** Dat is een eerlijke, scherpe, falsifieerbare positie — veel beter dan "wij bezitten het getal."

**Tweede afhankelijkheid: de gelijk-vermogen normalisatie.** Het resultaat gebruikt de inputgain √(1−ρ²) die de totale variantie op 1 fixeert. Zonder die normalisatie (laat de variantie divergeren) verandert de trade-off en valt 0.707 weg. Verweer: gelijk-vermogen is de *juiste* vergelijking (vergelijk systemen bij gelijk energiebudget); "wie heeft de grootste variantie" is een ontaarde vraag die altijd ρ→1 wint. Maar het blijft een modelleer-commitment, expliciet te vermelden.

**Derde: lineair-Gaussisch.** De exacte ρ²/(1−ρ²) splitsing geldt strikt voor de lineaire Gaussische AR(1). Voor algemene niet-lineaire Markov-dynamica is het de linearisatie nabij het stationaire punt — een benadering, geldig in het regime waar de niveau-transitie zich afspeelt (kleine fluctuaties rond een metastabiele set, precies de PCCA+ setting uit [[rst-fusion-operator-formalization]]). Buiten dat regime kan het optimum schuiven. Eerlijk te vermelden.

**Vierde, belangrijk — het is een tweede-moment-resultaat, geen Shannon-resultaat.** Ik heb de informatie-theoretische route getest en die geeft 0.707 *niet* schoon. De predictive information van een Gaussische AR(1) is `I = −½ log(1−ρ²)`, monotoon stijgend in ρ → divergeert bij ρ=1 (alleen-integratie, geen optimum). De entropie-rate ∝ ½log(1−ρ²) → daalt monotoon. Hun product/combinatie in *log*-vorm geeft geen 1/√2. **Het 1/√2 leeft op het niveau van variantie/vermogen (tweede moment), niet van Shannon-informatie (log).** Dat is een echte bevinding, geen zwakte mits eerlijk: het vertelt ons dat ρ_eff intrinsiek een *vermogens/amplitude*-grootheid is (consistent met spectraalradius = gain), en dat het optimum vermogens-equipartitie is, niet informatie-equipartitie. Wie 0.707 in een Shannon-grootheid zoekt, zoekt op de verkeerde plek.

**Vijfde: is dit echt GCLT's ρ_eff?** GCLT's ρ_eff = spectraalradius van een connectiviteitsmatrix, genormaliseerd [0,1]. In het multivariate model `x(t+1)=Wx(t)+ruis` speelt de spectraalradius van W exact de rol van ρ (de traagste mode domineert de stationaire vermogensbalans). De identificatie is schoon in het lineaire geval; de normalisatie [0,1] volgt automatisch uit stabiliteit (ρ<1). Caveat: voor een echte multivariate W met meerdere eigenwaarden is "ρ²" de bijdrage van de dominante mode; sub-dominante modes dragen ook bij, en de schone scalaire splitsing geldt strikt bij één dominante mode (rang-1-achtig regime). Dit raakt aan de open ρ_eff↔subdominante-gap kwestie uit [[rst-fusion-operator-formalization]] — dezelfde naad.

---

## 8. Verdict

| Vraag | Status na deze afleiding |
|---|---|
| Is ρ*=0.707 afgeleid? | **JA — als equipartitiepunt van geheugen- vs. versvermogen in een genormaliseerde lineair-Gaussische niveau-recursie.** Exact, niet numerologie. |
| Hangt het van een willekeurige doelkeuze af? | NEE — robuust over product/min/entropie (elk symmetrisch balans-doel). |
| Wat is de load-bearing aanname? | **Symmetrie:** integratie en differentiatie wegen gelijk. Verdedigbaar (IIT-balans) maar een inhoudelijke claim, falsifieerbaar. |
| Andere afhankelijkheden? | Gelijk-vermogen normalisatie (juiste vergelijking); lineair-Gaussische benadering (geldig in het transitie-regime); vermogens- niet Shannon-grootheid. |
| Verklaart het waarom ρ=1 fout is? | **JA** — ρ=1 maximaliseert alleen integratie en doodt differentiatie; het optimum is binnen-stabiel op het half-power punt. |
| −3dB brug? | JA — 1/√2 amplitude = half power; de twee eerdere gissingen zijn één feit. |
| Zonegrenzen 0.5/0.85 afgeleid? | NEE — alleen bij benadering (beide op ~75–80% van max balansproduct); waarschijnlijk aparte herkomst. |

**Statusverschuiving:** ρ* is van "RST bezit het getal zonder rechtvaardiging" naar **"ρ*=1/√2 is het symmetrische vermogens-equipartitie-optimum van het minimale lineaire niveau-model, exact onder een expliciete, falsifieerbare symmetrie-premisse."** Dit is het soort resultaat dat het paper van filosofie-van-de-fysica naar een paper-met-een-afgeleide-constante tilt — mits de vier caveats (symmetrie, gelijk-vermogen, linearisatie, tweede-moment) eerlijk in de tekst staan.

**Wat dit NIET doet:** het leidt ρ* af *gegeven* dat ρ_eff de relevante grootheid is en dat het doel symmetrisch is. Het bewijst niet dat een biologisch brein op 0.707 zit (dat is de empirische PCI-brug, nog te testen), en het sluit de unfolding-blootstelling (F11) niet — die blijft de zwaarste open zwakte. Het sluit één van de drie pre-submission gaten uit [[rst-paper-draft-v1]] §8: gat (1), de ρ*-afleiding.

---

## 9. De multivariate generalisatie (2026-06-24)

Het 1-D resultaat tilt naar een echt venue-resultaat zodra het overleeft in `n` dimensies. Neem:

```
x(t+1) = W x(t) + B ξ(t),     x ∈ ℝⁿ,  ξ witte ruis cov = I,  W een n×n matrix.
```

De stationaire covariantie Σ lost de **discrete Lyapunov-vergelijking** op:
```
Σ = W Σ Wᵀ + B Bᵀ.
```
Neem het spoor (totaal toestandsvermogen), met gelijk-vermogen normalisatie tr(Σ) = 1:
```
tr(Σ) = tr(W Σ Wᵀ)  +  tr(B Bᵀ)  =  1.
          ↑                ↑
   GEHEUGEN (A)      NIEUWHEID (B)
```
**Dezelfde decompositie als in 1-D** — A + B = 1, equipartitie-optimum A = B = ½. De vraag is nu: wanneer levert ρ(W) = spectraalradius = 1/√2 die equipartitie?

### 9a. Normaal W + isotrope input — exact oplosbaar

Zij W normaal (W = U Λ Uᵀ, orthonormale eigenvectoren, eigenwaarden λ_i — bv. symmetrisch) en B Bᵀ = b²I isotroop. In de eigenbasis ontkoppelt het systeem in `n` onafhankelijke AR(1)'s. Mode i: stationaire variantie σ_i² = b²/(1−λ_i²). Dan:
```
A = Σ_i λ_i² σ_i² = Σ_i  λ_i² · b²/(1−λ_i²),     tr(Σ) = Σ_i b²/(1−λ_i²) = 1.
```
De **geheugenfractie** is een gewogen gemiddelde van λ_i²:
```
A = ⟨λ²⟩_w = Σ_i w_i λ_i²,    w_i = (1−λ_i²)⁻¹ / Σ_j (1−λ_j²)⁻¹.
```
De gewichten w_i zijn groter voor λ_i dichter bij 1: **de traagste modes domineren de vermogensbalans.** Dit is geen toeval — het is precies de spectraalgap/metastabiliteit-structuur die ook bepaalt of er überhaupt een niveau-transitie is ([[rst-fusion-operator-formalization]]). Dezelfde naad.

### 9b. De kernconclusie — 0.707 is het GECOARSEGRAINde optimum

**Geval 1 — één trage mode + (n−1) snelle modes (λ≈0):** equipartitie A=½ geeft (uitwerken):
```
λ_1² = n/(n+1)   ⟹   ρ* = λ_1 = √(n/(n+1)).
```
- n=1: ρ* = 1/√2 = 0.707 ✓ (herstelt 1-D)
- n=2: ρ* = √(2/3) ≈ 0.816
- n→∞: ρ* → 1

Dus mét veel snelle modes die het versvermogen-budget aftappen, moet de trage mode *méér* geïntegreerd zijn (dichter bij 1) om de helft van het totale vermogen als geheugen te dragen. **0.707 is exact het optimum van een effectief 1-dimensionaal niveau.**

**Geval 2 — alleen trage modes, na coarse-graining:** als de snelle modes al zijn uitgeïntegreerd (precies wat PCCA+/lumping doet) en de `m` behouden modes dezelfde tijdschaal λ delen, dan A = λ² (gewogen gemiddelde van identieke waarden), dus:
```
equipartitie ⟹ λ = 1/√2,   ONAFHANKELIJK van m.
```
**Dit is de schone, principiële resolutie:** ρ* = 1/√2 is een eigenschap van het **gecoarsegrainde niveau-kernel Q_{k+1}** — ná de §3.2 lumping, waar je per constructie alleen de trage/metastabiele modes hebt behouden en de snelle hebt uitgeïntegreerd. Het getal 0.707 hoort NIET bij de ruwe hoog-dimensionale micro-dynamica; het hoort bij de effectieve kernel ná de reductie. **De lumping is precies wat het systeem effectief laag-dimensionaal maakt, en in die gereduceerde beschrijving is 0.707 het equipartitie-optimum.** Dit *versterkt* de architectuur i.p.v. hem te patchen.

**Algemeen (trage modes met spreiding):** A = ⟨λ²⟩_w = ½, en omdat ρ(W) = max λ_i ≥ √⟨λ²⟩_w:
```
ρ* ≥ 1/√2,   gelijkheid ⟺ alle behouden modes tijdschaal-ontaard (gelijke λ).
```
**ρ* = 1/√2 is dus een ONDERGRENS op de optimale spectraalradius van de gereduceerde kernel, bereikt bij tijdschaal-degeneratie; spreiding in het trage spectrum duwt het optimum omhoog richting 1.**

### 9c. Adversariële test van de multivariate stap

- **Niet-normale W (de echte open rand).** De ontkoppeling in onafhankelijke modes eist W normaal (orthogonale eigenvectoren). Generieke echte dynamica is **niet-normaal** (niet-reversibel): niet-orthogonale eigenvectoren, transiënte amplificatie, het pseudospectrum telt i.p.v. het spectrum. Dan is tr(WΣWᵀ) ≠ Σλ_i²σ_i² en moet je de volledige Lyapunov-oplossing nemen; het optimum kan verschuiven. **Dit is exact dezelfde niet-normaliteit/niet-reversibiliteit-rand die al openstaat bij de fusie-operator (PCCA+ veronderstelt reversibiliteit).** Consistente open frontier, geen nieuw gat — en het werk dat één van beide sluit, sluit waarschijnlijk beide.
- **Isotrope input.** B Bᵀ = b²I is een aanname; anisotrope input herweegt de modes. Verdedigbaar als "geen voorkeursrichting in de ruis" default, maar te vermelden.
- **Wat dit wél vestigt:** in de normaal-isotrope klasse is ρ* = 1/√2 niet langer een 1-D toeval maar de **exacte ondergrens-optimum van de gecoarsegrainde kernel**, met een schone afhankelijkheid van de modestructuur (n/(n+1) pre-lumping; 1/√2 post-lumping). Dat is venue-grade: een afgeleide constante mét haar geldigheidsdomein.

**Statusverschuiving (multivariate):** ρ*-afleiding van "1-D modelafleiding" naar "exact ondergrens-optimum van de gereduceerde Markov-kernel in de normaal-isotrope klasse, met de niet-normale uitbreiding als de enige open rand — gedeeld met de fusie-operator." Pre-submission gat (1) is hiermee niet alleen 1-D gesloten maar multivariate verankerd.

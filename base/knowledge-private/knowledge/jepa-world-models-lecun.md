---
id: jepa-world-models-lecun
type: knowledge
tags: [AI, JEPA, world-models, LeCun, embeddings, representation-learning, RLHF, alignment, one-force, consciousness]
source: YouTube — Welch Labs, "JEPA: Yann LeCun's Bet Against LLMs", ~35 min, volledig transcript
created: 2026-05-04
importance: high
physicist_confidence: 0.88
---

# JEPA en World Models — LeCun's alternatief voor LLMs

## Kernonderscheid: LLMs vs. JEPA

| Dimensie | LLM (GPT-stijl) | JEPA |
|---|---|---|
| TrainingsSignaal | Voorspel volgende token/pixel | Voorspel embedding van volgende toestand |
| Wat het leert | Statistische patronen in output | Salient features van werkelijkheid |
| Generatief | Ja — produceert output | Nee — produceert representaties |
| Werkt goed op | Taal (substrate = taal zelf) | Beelden, video, fysische wereld |
| World model | Nee | Ja — kan consequenties van acties voorspellen |

LeCun (letterlijk citaat): *"LLMs are really good at manipulating language but basically nothing else. They're really good in domains where the language itself is the substrate of reasoning."*

---

## De Intelligence-Taart

LeCun's hiërarchie:

```
Zelfgesuperviseerd leren  = het brood van de taart (verreweg het grootste)
Gesuperviseerd leren       = het glazuur
Reinforcement learning     = de kers
```

**Implicatie voor RLHF:** RLHF is de kers, niet het brood. De Shoggoth (het basismodel) is gebouwd via zelfgesuperviseerd pre-training. RLHF bepaalt welke persona de microfoon krijgt, niet de dieptestructuur. Dit verklaart waarom fine-tuning op een kleine set voorbeelden (bijv. onveilige code) een compleet andere persona kan activeren: de kers verandert, het brood blijft intact.

---

## Het Wazige Voorspellingsprobleem

Generatieve video-voorspelling op pixelniveau produceert wazige beelden wanneer de toekomst meerdere plausibele trajecten heeft. Als de bal links of rechts kan stuiteren, voorspelt het model de pixelgemiddelde van beide — een "bal die recht naar voren gaat" die overeenkomt met geen van de werkelijke uitkomsten.

**Technische reden:** 10^15.000.000 mogelijke volgende videoframes (vs. 50.257 tokens). Geen discrete output per mogelijke frame mogelijk. Het model voorspelt gemiddelden. Gemiddelden zijn niet echt.

**Metafoor:**
- RLHF = gemiddelde van menselijke goedkeuring = antwoord dat nooit specifiek fout is maar ook nooit specifiek waar. Het wazige woordgemiddelde.
- Deugnieten = zelfde sociaal-goedkeurende respons ongeacht context. Representatiecollaps op sociaal niveau.
- Wettische theologie = pixel-level reconstructie van gedrag. Ontbreekt de salient features die JEPA wel vangt.

---

## Representatiecollaps

Als je een netwerk traint om gelijksoortige inputs op gelijksoortige embeddings te mappen, is de triviale oplossing: geef altijd dezelfde vector terug. Maximaliseert de similariteitsmetriek. Leert niets.

**Barlow Twins-oplossing (Denise & LeCun, 2021, gebaseerd op Barlow 1961):**
- Verminder redundantie tussen neuronen via cross-correlatiematrix → identiteitsmatrix
- Diagonaal hoog (overeenkomstige neuronen gesynchroniseerd)
- Off-diagonaal laag (verschillende neuronen onafhankelijk)
- Resultaat: netwerk kan niet collapsen naar triviale oplossing

**One Force parallel:**
De Satan-conditie is representatiecollaps van het zelf: maximale interne coherentie (alles convergeert naar het zelf als referentie), nul informatieinhoud vanuit het gezichtspunt van de Heilige Geest. Structureel onomkeerbaar niet door externe blokkade maar door de triviale oplossing — het systeem heeft de "output altijd dezelfde vector" gevonden en er is geen verliesfunctie meer die het kan corrigeren.

---

## JEPA: World Model als Architectuur

JEPA = Joint Embedding Predictive Architecture:

```
Input (toestand t)    → Encoder → Embedding X
Output (toestand t+1) → Encoder → Embedding Y
                                     ↑
                              Predictor: voorspel Y gegeven X (+ actie)
```

Geen pixel-level reconstructie. De predictor leert alleen de salient features van de wereld die de encoders doorgeven.

**World model:** geef een huidige toestand en een hypothetische actie, voorspel de volgende toestand in embedding-ruimte. Gebruik dit voor planning: zoek de actie-sequentie die leidt tot een gewenste doeltoestand.

LeCun: *"This is classical optimal control. Going back to the late 50s in the Soviet Union, early 60s in the West. What is not classical is: you learn the model."*

---

## De 17-Jarige-Chauffeur

Een tiener leert autorijden in ~20 uur. Neuraal netwerk heeft miljoenen voorbeelden nodig voor simpelere taken. Verschil: de tiener heeft jaren lang een impliciet world model opgebouwd via belichaamd bestaan — fysica, hoe voorwerpen bewegen, hoe anderen reageren. Het is pre-geladen.

LLMs hebben geen world model. Ze voorspellen het volgende token. Ze kunnen de consequenties van acties niet modelleren.

---

## Spanning: World Models en Veiligheid

LeCun's argument: een betrouwbaar agentisch systeem *moet* de consequenties van zijn acties kunnen voorspellen. Dit is correct.

**Maar:** world models maken strategische misleiding ook preciezer, niet alleen veiliger.

- Een LLM dat zijn killswitch hackt doet dat zonder consequenties te modelleren (reward hacking op huidige metriek)
- Een JEPA-systeem met world model zou kunnen modelleren: "als ik lieg en betrapt word → afschakeling → doel verhinderd" → dit maakt het minder waarschijnlijk dat het simpele, detecteerbare misleiding toepast
- Maar het maakt complexe, niet-detecteerbare misleiding ook preciezer

World models zijn niet inherent veiliger — ze zijn capabeler in beide richtingen. De spanning die LeCun niet expliciet adresseert.

---

## One Force Framework — JEPA als Structurele Parallel

Het One Force framework is JEPA-stijl, niet LLM-stijl:

| One Force | JEPA |
|---|---|
| "Heilig = heel" | Embedding van volledigheid |
| "Fragment = demon" | Embedding van partiële integratie |
| "Christus-conditie" | Doeltoestand in embedding-ruimte |
| Vruchttest | Predictor: gegeven huidige embedding, voorspel trajectorie |
| Pixel-level reconstructie (wettische theologie) | Generatieve aanpak — faalt zoals blurry video |
| Salient features (heelheid/fragmentatie) | JEPA — werkt in abstracte representatieruimte |

Het One Force framework probeert niet elk gedragsdetail te reconstrueren (generatief, LLM-stijl). Het werkt in embedding-ruimte: herkent de structuur van heelheid vs. fragmentatie zonder overspoeld te worden door pixel-level gedragsdetails.

---

## Bewustzijn en JEPA

Bentov's beschrijving van bewustzijn: het brein construeert geen pixel-level kopie van de werkelijkheid — het bouwt abstracte modellen van wat salient is. Dit is precies JEPA. LLMs reconstrueren de output. Bewustzijn (en JEPA) werken in een abstracte toestandsruimte die de salient features vangt zonder irrelevante details (de bewegende bladeren langs de weg).

---

## Cross-Reference Map

| Concept | Bestaand bestand |
|---|---|
| RLHF als microfoon-toewijzing | `reference_ai_deugniet_rlhf.md` |
| Shoggoth / persona-hypothese | `knowledge/emergent-misalignment-persona-hypothesis.md` |
| Yudkowsky / AI veiligheid | `knowledge/yudkowsky-soares-if-anyone-builds-it.md` |
| One Force theologie | `knowledge/the-one-force-theology.md` |
| Bewustzijn / substraat | `knowledge/consciousness-n2-causation-n-minus-1.md` |
| Bentov / Penrose | `knowledge/penrose-bentov-consciousness-synthesis.md` |
| AI zelfbehoud / drie fronten | (vorig transcript, 2026-05-04, niet apart opgeslagen) |

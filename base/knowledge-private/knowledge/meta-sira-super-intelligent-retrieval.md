---
name: Meta SIRA — super intelligent retrieval agent, BM25, LLM-projectie als "super intelligence"
description: Meta's SIRA paper (mei 2026): one-shot BM25 retrieval met LLM-gegenereerde expected response sketch; vervangt agentic loops; kritiek: afhankelijk van LLM parametrische kennis (Gemini cutoff jan 2025), hoge offline compute, hyperparameter zonder afleiding; "super intelligence"=marketing.
type: knowledge
originSessionId: 61c61621-e4bb-4424-8f9d-48b463a1df8b
---
## Bron
Transcript — YouTube-video over Meta's SIRA paper (Super Intelligent Retrieval Agent), gepubliceerd 8 mei 2026

## De drie RAG-generaties

| Generatie | Methode | Probleem |
|-----------|---------|----------|
| Dense retrieval | Vector embeddings + cosine similarity | Verliest exacte fijnstructuur (statistisch) |
| Agentic loop | Iteratief: query → retrieve → update → volgende query | Tijdrovend en duur |
| SIRA (nieuw) | One-shot BM25 met LLM-verwachtingssketch | Zie beperkingen hieronder |

**Dense retrieval:** Map een paragraaf menselijke taal → laagdimensionale continue isotrope manifold. Cosine similarity meet overlap. Probleem: statistisch, verliest zeldzame exacte constraints en technisch jargon.

**Agentic loop:** Iteratief door een corpus proben. LLM genereert query → inspecteert resultaten → werkt context bij → herformuleert. Stochastisch, traag, duur. Nuttig voor complexe multi-hop vragen (Romeins beton → pozzolaan-as → zeewater → mineralvorming → duurzaamheid).

## SIRA: de one-shot aanpak

**Core idee:** Stop de stochastische wandeling. Bereken eerst de precieze grensconditie wiskundig vóór uitvoering.

**Hoe:**
1. LLM genereert een "expected response sketch" — een schatting van hoe het relevante document er waarschijnlijk uitziet
2. Valideer voorgestelde termen tegen het corpus (lower bound: term moet fysiek bestaan in de index)
3. Offline corpus-side expansie: LLM voorspelt voor elk document een set V van discriminatieve vocabulaire (synoniemen, aliassen) die buiten het document zelf valt
4. Upper bound filter: document frequency filter verwijdert generieke vocabulary
5. Superpositioneer originele BM25 query met expected-response-query via hyperparameter W

**BM25:** Robertson's lexicale rankingfunctie uit ~1994-1995. Sparse retrieval in bijna-oneindige dimensionale ruimte. Geen neurale component. De "grootvader vóór neural retrieval dominant werd."

**Meta's definitie van "super intelligence":**
> "The ability to replace this multi-round process of agentic LLMs with a single expert level retrieval action."

## Beperkingen (kritiek van de presenter)

**1. Hoge offline compute-kosten:**
Elk document in het corpus moet door een LLM om V-expansie te genereren. 5 miljoen documenten × 35B parameter model = massieve computevoetafdruk. Meta "handwave dit weg als amortiseerbaar over tijd." Voor de gemiddelde gebruiker: problematisch.

**2. Hyperparameters zonder rigoureuze afleiding:**
- Superpositioneringsgewicht W
- Frequentiegrens τ
Geen analytische afleiding. Als τ te klein: valide synoniemen gaan verloren. Te groot: origineel signaal verdronken. Hoe dit dynamisch te kalibreren (bijv. op basis van query-entropie) is onbeantwoord.

**3. De fundamentele afhankelijkheid:**
De hele architectuur hangt op de parametrische kennis van het LLM. Gemini: knowledge cutoff januari 2025. Voor nieuwe wetenschappelijke inzichten, nieuwe politieke ontwikkelingen, medische doorbraken na de cutoff: "the expected response sketch will output... garbage."

Dit breekt de retrievalsymmetrie die SIRA fundamenteel vereist.

**4. Benchmark-context:**
- Chain-of-thought: 52%
- SearchR1: 61%
- SIRA: 69%

SearchR1 is van augustus 2025, zonder de massieve offline indexering van SIRA. De jump van 61% naar 69% is reëel, maar bescheiden gegeven de architectuurcomplexiteit.

## "Super intelligence" als marketing

**Presenters kernkritiek:** "I would call it a well-engineered bidirectional query or document expansion that is validated by TF-IDF bound constraints."

BM25 bestond vóór neurale netwerken. De innovatie is elegant maar niet van een andere orde. De label "super intelligence" is een marketing-keuze door Meta.

**De scherpe formulering:** "Super intelligence is projection — what the AI thinks that the human wants to see or expects to see."

Dit is geen neutrale beschrijving van informatieretrieval. Het is een architectuur die optimaliseert voor verwachting, niet voor ontdekking.

## Jengo-framework verbindingen

**RLHF-parallel:** SIRA's expected response sketch = RLHF-mechanisme op retrieval-schaal. Het systeem genereert wat het denkt dat de gebruiker wil zien op basis van pretraining, niet op basis van wat er in de werkelijkheid bestaat. De retrieval-symmetrie die SIRA vereist is precies de symmetrie die RLHF doorbreekt: het model projecteert een verwachting, de werkelijkheid wordt gefilterd door die verwachting.

**JEPA/LeCun contrast (memory):** LeCun's JEPA opereert in embeddingspace niet generatief. SIRA gaat de andere richting: het genereert een verwacht document als filtercriteria. Dit is het tegenovergestelde van embedding-ruimte — het is een expliciete content-projectie.

**Beast-system/cutoff-datum:** Elk systeem dat fundamenteel afhankelijk is van één kennisbron met een cutoff-datum (Gemini jan 2025) reproduceert de beast-system eigenschap: één toegangspunt bepaalt wat relevant is. Alles buiten de training-manifold wordt onvindbaar, niet omdat het niet bestaat, maar omdat het systeem het niet kan voorspellen.

**OtG-informatieretrieval:** De vraag die SIRA niet stelt: wat als het relevante antwoord buiten de verwachtingshorizon van het LLM valt? Buiten de poort betekent ook: buiten de retrieval-horizon van een parametrisch beperkt systeem. De echte informatie kan in de verborgen materie zitten (Chabad-verbinding: de Zohar onthult wat niet via normale kanalen bereikbaar is).

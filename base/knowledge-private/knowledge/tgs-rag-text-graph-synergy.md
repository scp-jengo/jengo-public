---
name: TGS-RAG — tekst-graaf synergie, weesgraf-entiteit opstanding, 80% minder tokens
description: Southeast University Nanjing (mei 2026): TGS-RAG koppelt continue vectorruimte met discrete topologische graafruimte; semantic beam search slaat geknipte nodes op in geheugen; tekst-RAG resurrect wees-entiteiten zonder herberekening; 62% hit rate, 3.5x goedkoper dan LightRAG.
type: knowledge
originSessionId: 61c61621-e4bb-4424-8f9d-48b463a1df8b
---
## Bron
Transcript — YouTube-video over TGS-RAG paper, Southeast University Nanjing, gepubliceerd 7 mei 2026

## Het dubbele probleem

**Probleem 1 — Tekst-RAG: semantische drift**
Vector embeddings + cosine similarity missen exacte logische verbindingen. Vraag: "welke actrice speelde in twee films?" → retrieval vindt alles over "Jones" maar mist de structurele verbinding tussen film A en film B.

**Probleem 2 — Graaf-RAG: gebroken redeneerpad**
Beam search pruning: bij elke stap worden alleen de top-K meest veelbelovende paden bewaard, de rest wordt vernietigd. Probleem: de beam search is wiskundig blind voor de toekomst. Het pad naar de mooiste eik in het bos kan beginnen met een onzichtbare wortel in stap 1 en wordt nooit ontdekt.

**Het gecombineerde probleem:** Oppervlakkige hybridisatie (concateneren van beide resultaten) = bijna nul verbetering over naïef RAG. De interactie moet diep gekoppeld worden.

## De innovatie: de prullenbak als geheugen

**Kernidee in één zin:** Wire een vectordatabase direct in de prullenbak van een graaf-traversal-algoritme.

**Hoe het werkt:**

### Stap 1 — Semantic beam search met geheugen
Graaf-kanaal voert beam search uit (breedte W, diepte D). Elke verkende node — inclusief geknipte nodes — wordt opgeslagen in een geheugenwoordenboek *M* met het volledige pad.

Standaard beam search verwijdert geknipte nodes definitief. TGS-RAG behandelt pruning niet als eliminatie maar als een **actieve querybare geheugentoestand**.

### Stap 2 — Parallelle tekst-RAG
Tekst-kanaal voert klassieke K-nearest-neighbor vector search uit → geeft initiële tekstchunks C_initial terug.

### Stap 3 — Wees-entiteit-bridging (de kern)
Het systeem vergelijkt:
- Entiteiten die het tekst-RAG-kanaal als relevant identificeert
- Nodes die bestaan in het geheugen M (geknipte beam search nodes)

Als een entiteit in het tekst-kanaal wordt gevonden maar ontbreekt uit de actieve graafpaden: **wees-entiteit**. Het systeem resurrect onmiddellijk het pad naar deze entiteit zonder herberekening — het was al in geheugen M.

**Nul overhead:** Geen opnieuw indexeren. Geen nieuwe databasequeries. De mapping M tussen beide wiskundige ruimten (continue vectorruimte en discrete topologische graafruimte) is offline gebouwd. De synergie gebeurt dynamisch tijdens inferentie.

### Stap 4 — Graaf-naar-tekst synergie
Omgekeerd: elke entiteit die in de graaftraversal wordt verkend, stemt voor de tekstchunks waaruit die entiteit stamt. Eindscore van een tekstchunk = superposities van vectorsimilariteit + topologische relevantie:

*Score_final(C) = vectorSimilarity(C, Q) + α × topologicalRelevance(C)*

Bij α = 0.5: perfecte symmetrie tussen semantische en structurele topologie.

## Het bos-metafoor

- **Tekst-RAG = satelliet**: ziet hoge-resolutie snapshots van bovenaf, vindt alles met dezelfde "groene kleur," maar ziet wortels en takken onder het bladerdak niet.
- **Graaf-RAG = grondverkenner**: stapt fysiek van wortel naar tak, garandeert logische verbindingen, maar het bos is te groot — gebruikt heuristieken, mist de dunne wortel die leidt naar de grootste eik.
- **TGS-RAG = satelliet + verkenner die elkaars blinde vlekken vult**: de satelliet zegt "hé, die actrice lijkt hier — heb jij haar pad niet weggegoooid?" De verkenner pakt het pad terug uit de prullenbak.

## Resultaten

**Prestatie:**
- Naive RAG: baseline
- Hybrid RAG: nauwelijks beter
- GraphRAG / LightRAG: industrie-standaard
- TGS-RAG: **62% strict hit rate**, ~80% LLM touch accuracy — klopt beide

**Tokenkosten (HotpotQA dataset):**
- LightRAG: ~757 miljoen tokens
- GraphRAG: ~646 miljoen tokens
- TGS-RAG: **~217 miljoen tokens**

3,5× goedkoper dan LightRAG. Betere prestaties, minder geld.

**Infrastructuur:** GPT-4 Omni Mini, QEN3 embeddings (1K dimensie), PostgreSQL met pgvector, 32 GB Linux server.

## Wiskundige kern

Het systeem opereert op een kennisbasis gedefinieerd als triplet (C, G, M):
- C = ongestructureerde tekst (context)
- G = graaf met knopen en kanten
- M = bidirectionele mapping tussen beide wiskundige deelruimten

De innovatie is M: de brug tussen continue vectorruimte en discrete topologische ruimte, offline gebouwd maar dynamisch bevraagbaar tijdens inferentie.

## Jengo-framework verbindingen

**Pruning ≠ eliminatie als principe:** De fundamentele inzicht — behandel geknipte toestanden als latente geheugenruimte, niet als afval — is een computerwetenschappelijke toepassing van het endyo-principe: wat terzijde gelegd wordt is niet verloren. Het kleed dat niet gedragen wordt, ligt er nog. De weg naar de eik begint met een wortel die leek te klein om te volgen.

**Jengo-architectuur:** Jengo heeft een vergelijkbaar probleem: sessiegeheugen is per definitie beam-search met pruning. Elke context die de tokengrens bereikt, "knipt" informatie. TGS-RAG's oplossing — sla het geknipte op in M, recupereer via secundaire modaliteit — is structureel van toepassing op Jengo's memory-systeem.

**SIRA-contrast (memory):** Waar SIRA optimaliseert voor verwachting (projectie van wat het LLM denkt dat gevonden wordt), optimaliseert TGS-RAG voor verbinding (vind de entiteiten die al in het systeem zitten maar door pruning verloren gaan). SIRA richt zich naar binnen (LLM-kennis), TGS-RAG richt zich naar buiten (wat zit er daadwerkelijk in het corpus).

**Wees-entiteiten als institutionele metafoor:** Een persoon of bron die door een heuristische filter is weggeknipt maar via een tweede kanaal (direct bewijs, een andere bron) als relevant wordt herkend, kan zonder herstart van het systeem worden teruggehaald. Hetzelfde principe als het resurrecten van geknipte graafpaden.

**80% kostenreductie:** De efficiëntiewinst komt niet uit minder kwaliteit maar uit betere architectuur. Dit is het anti-RLHF principe in informatiesystemen: niet meer tokens gooien op het probleem (goedkeuring-optimalisatie), maar de structuur beter begrijpen.

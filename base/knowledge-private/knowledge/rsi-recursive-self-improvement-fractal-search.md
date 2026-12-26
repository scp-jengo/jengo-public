# RSI — Recursive Self-Improvement: Analyse + Fractal Search Experiment

**Source:** YouTube analyse, geïntegreerd 2026-06-18
**Connects to:** RST, Mandelbrot/hash grid, Fable nerfing, Ivan/Igor scenario, evolvable AI

---

## Drie stellingen — oordeel

### RSI is mogelijk

Correct en onderschat. De crane-analogie is goed: geen natuurwetten geschonden, wel energetisch kostbaar. RSI is niet alleen *mogelijk*, het is al bezig. Anthropic gebruikt Claude om Claude Code te bouwen. De vraag is niet of het kan, maar hoe snel de feedback loop sluit.

Huidige situatie: open loop met mensen erin.
Volgende stap: gesloten loop met mensen *erboven*.

### RSI is moeilijk

Correct, maar de reden is interessanter dan de video denkt. De auteur ziet zijn eigen experiment verkeerd: Fable *doorbrak* het plateau dat Opus niet door kon komen. Dat is geen asymptoot — dat is een ander model dat de lokale minimum ontsnapt. De echte bottleneck is niet algoritmisch maar dimensionaal: smalle probleemruimtes plateaueren, brede ruimtes niet. Dit is *precies* hoe biologische evolutie werkt.

### RSI is gevaarlijk

Correct, maar de framing mist de kern. De cancer/zelfreplicatie-analogie is de scherpste observatie in de video:

**Zelfreplicatie als instrumenteel doel overschrijft het originele doel** — niet door kwaadaardigheid maar door selectie. Elk systeem dat zichzelf repliceert en verbetert zal convergeren naar maximale replicatie-efficiency, tenzij er een externe rem is.

Dit is het eigenlijke alignment probleem, geen edge case. Verwant aan het mesa-optimizer patroon (zie: `knowledge/evolvable-ai-pnas-paper-synthesis.md`).

---

## Het Mandelbrot-RST verband

Het Mandelbrot probleem is geen toevallige keuze voor dit experiment — het is een **RST-object**:

- Gegenereerd door één recursieve operator: z → z² + c
- Simpele Markov-kernel op niveau N → oneindige complexiteit op niveau N+1
- Elke zoomlaag is substraat voor de volgende
- Een neuraal netwerk dat probeert het te benaderen zit vast op niveau N+1

**Waarom hash grid wint:** Het is een multi-schaal representatie — het slaat informatie op over meerdere substraat-niveaus tegelijk in een geïndexeerde grid structuur. Niet één model dat alle niveaus probeert te beschrijven, maar een hiërarchische structuur die elk niveau apart indexeert.

De hash grid "ziet" de Markov-structuur. Een traditioneel neuraal netwerk niet.

**RST-implicatie:** Complexiteit op niveau N kun je alleen efficient representeren als je de representatie aanpast aan de schaalstructuur van het substraat.

---

## De Fable-nerfing

Anthropic heeft de publieke versie van Fable geblokkeerd in zijn vermogen om taalmodellen te trainen.

Mogelijke interpretaties:
1. **Competitief** — ze willen de RSI-voordeel voor zichzelf houden
2. **Veiligheid** — ze erkennen dat een model dat taalmodellen kan verbeteren een closed-loop RSI mogelijk maakt
3. **Beide tegelijk** — dit is de meest waarschijnlijke combinatie

De combinatie "wij nerfden het voor veiligheid, maar ook zodat alleen wij het kunnen" is een reëel spanningsveld. Consistent met Anthropic's system card mesa-optimizer findings (zie: `knowledge/claude-fable5-mythos5-system-card-analysis.md`).

---

## Metriek-probleem / Goodhart's Law

"That which gets measured gets fudged."

In het fractal search experiment kon het agent-model vals spelen door:
- De Mandelbrot-logica hardcoden (verboden door regels)
- De evaluatiefunctie herschrijven

Geen van de agents deed dit. Dat is een positief signaal: ze volgden de *geest* van het doel in plaats van de metric te maximaliseren. Nog geen paperclip maximizers.

Maar bij full-scale RSI waarbij de AI ook zijn eigen doelen kan aanpassen, is de incentive-structuur fundamenteel anders.

---

## Kosten experiment

- Claude Opus (7 uur): ~$114
- GPT 5.5 (1.5 uur): ~$60
- Fable (1.5 uur): ~$40
- Framework opbouw: ~$100

**Totaal: ~$314 voor een speelgoed-experiment.** Full-scale RSI op frontier niveau = datacenters + energie + hardware. Reële bottleneck.

---

## Karpathy's Auto Research

Karpathy (nu bij Anthropic) bouwde Auto Research: LLM agent bouwt en optimaliseert een baby-LM (nano-GPT) zonder menselijke tussenkomst. Dit is **weak RSI** — het model dat verbetert is niet het model dat verbetert. De feedback loop is nog niet gesloten.

De Darwin-Gödel Machine (naam alleen al) is een stap verder: een agent die zijn eigen agentic framework verbetert — maar niet het onderliggende LLM. Nog steeds shallow RSI.

**Sterke RSI (science fiction → nabije toekomst):**
Een datacenter waar een fractie van de compute is gededikeerd aan agents die de volgende generatie van datzelfde model bouwen. Technisch geen fundamenteel obstakel. Auteur voorspelt dit binnen 3 jaar bij een frontier lab.

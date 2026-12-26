---
name: JuiceClaw — autonome AI YouTube kanaal, 10 weken, wat echt werkte
description: Builder bouwt volledig autonoom AI-financiekanaal (The Wolf), 35 dagen draaiende pipeline, 14+ API-providers, pivot naar menselijke aanwezigheid toen algoritme alleen de face-cam video's pakte — "AI revealed what I was actually trying to build"
type: knowledge
---

## De architectuur

Python-scraper → headlines → ChatGPT script → 11 Labs TTS → Remotion video rendering → CronJob upload 6:00 elke dag, nul menselijke interventie.

Karakter "The Wolf": samengesteld uit Jim Cramer (energie), Josh Brown (rationaliteit), Charlie Munger (no-filter), Jordan Belfort DiCaprio-versie (swagger), Michael Burry (doemscenario's).

Sleep-wake systeem: BIOS S3 sleep + Wake on LAN + Tailscale magic packets → PC wekt zichzelf op, draait pipeline, gaat terug slapen. Monitoren gaan niet eens aan. Task scheduler XML handmatig geschreven, geen AI-hulp.

MetaEditor (week 3): 4-fase pipeline die bewerkingstijd terugbracht van 15 uur naar 4 uur voor een 3-minuten video. Packager → Scavenger (B-roll van Pexels API) → Archivist (dev-logs als context-footage) → Assembly.

---

## De kernles — en de herkenning

Na 6 weken:
- The Wolf heeft nooit één video geüpload naar YouTube. Eén 6-seconden clip zonder voice en zonder scenes.
- De documentatiekanaal haalde 4.000 impressies op vroege video's maar 1,9% doorklikratio — niemand klikte.

**De pivot-inzicht:** "I thought I should use AI to remove myself from the content. I was creating my own presence, my face, my voice, my actual point of view as a liability to the channel. Something to be replaced, automated around, hidden. But I was the content the whole time."

De video's die *werkten* waren de video's waar hij zichzelf toonde, zijn eigen fouten op camera toegaf, zijn eigen denken documenteerde. Algoritme vond hem de dag dat hij stopte met zichzelf verbergen.

---

## De Wolf diagnose — "personality file but no actual personality"

The Wolf had vijf karakterdefinities in zijn bestanden. Maar: "It was just a robot reading random headlines and pretending to care. The energy felt reformed, mostly generic. It was just LARPing as someone who did."

Dit is de LeCun/JEPA-verbinding: het systeem produceerde de *vorm* van een persoonlijkheid zonder de *functie* ervan. Wazige voorspelling. RLHF-gemiddelde van vijf echte persoonlijkheden = geen van allen.

Vergelijk: Dr. Fox effect op schaal. De machine sprak met fluency over markten. Niemand keek.

---

## Technische lessen (praktisch voor Jengo-projecten)

1. **Multi-model fallbacks zijn kritieke infrastructuur**, niet optioneel. Claude Opus rate-limited op dag 1 (tier 1 account) → Gemini Flash 2.5 als primaire fallback.

2. **Nooit direct naar config file schrijven als de config ongeldig is.** OpenClaw doctor-commando probeerde te repareren en wipete de hele configuratie naar factory defaults. Gebruik CLI eerst, daarna chirurgische JSON edits.

3. **YouTube thumbnails zijn een hypothese, niet een definitief product.** Thumbnail wisselen na dag 1 verbeterde performance direct. Platform bracht de video terug in de incubatieperiode.

4. **Shorts fragmenteren het CTR-signaal** voor long-form technische content. YouTube kan het kanaal niet categoriseren. Eén March Madness short: volledig gefragmenteerd audience signal.

5. **4K iPhone footage kopiëren naar lokale SSD** voor DaVinci Resolve. Direct importeren van telefoon veroorzaakt massieve vertraging.

6. **CronJob scheduling errors:** dubbel draaien als de scheduling niet klopt. Fix de bug, vraag niet of twee video's per dag de juiste strategie is.

---

## De eigenlijke les — Jengo-mapping

"AI doesn't replace you, it just reveals what you're actually trying to build."

Hij dacht dat hij een shortcut bouwde. De shortcut leerde hem dat hij iets echts wilde bouwen. Juice Productions: echt mediabedrijf, BMI-overeenkomst, DistroKid-label, bankrekening — gedocumenteerd op camera terwijl het gebouwd wordt.

**Bouwer die Bouwer bleef:** The Wolf was een Pretendeerder — een karakter dat deed alsof het een Bouwer was. Toen de echte Bouwer zichzelf liet zien (face-cam, fouten, eigen denken), vond het algoritme hem.

**RLHF-parallel:** The Wolf = RLHF-product van vijf echte persoonlijkheden. Fluency zonder integriteit. Het verdween achter zijn eigen constructie.

**Verbinding met ai-direction-ordinary-voice-why memory:** De speaker in dat transcript (L2-vraag bouwer zonder terminologie) herkent exact hetzelfde: AI als admin-laag die de weg vrijmaakt voor menselijke creatie, niet als vervanging van menselijke aanwezigheid.

---

## Cijfers (10 weken)

- 9 videos (excl. shorts)
- Peak impressies per video: 8.600 (builder-era)
- CTR evolutie: 1,7% (generieke packaging) → 4,2% (meest recente video)
- Beste gemiddelde kijkduur: 76,7% op video 7 (face-cam, eigen fouten)
- 35 dagen autonome pipeline gedraaid
- 14+ API-providers geïntegreerd
- Elke storing gefixed binnen 24 uur — "that's the actual metric that matters"

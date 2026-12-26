# Agentic Control Loops — HumanLayer (Kyle) conference talk

**Source:** Conference talk transcript, "the 40,000 line PR problem" — Kyle (HumanLayer), integrated 2026-07-30.
**Companions:** `interpretability-rst-lrs-mapping.md` (eval-gaming/LGDT), `voynich`-slop analysis (epistemic Jevons), terminism (deterministic core / agentic shell), Era of Experience (harness > weights).

---

## 1. Wat de talk claimt

**Anti-patroon: de "blind Ralph loop."** Een bash-loop die een coding agent promptet (Geoff Huntley's Ralph-techniek, viral via Peter Steinberger's "stop prompting agents, design loops") produceert 40.000-regel PRs die niemand leest. Werkt alleen solo + niet-kritisch. De frontier-lab these (Open Claw, "all this code is read-only", Boris Cherny "mijn hele baan is loops schrijven") accepteert dat en investeert in geautomatiseerde verificatie i.p.v. leesbaarheid.

**Alternatief: control theory op je codebase.**
- **Set point** = gewenste toestand van de codebase t.o.v. één meetbare eigenschap.
- **Sensor** = meet huidige toestand → measured error. Deterministisch (ast-grep, eslint), agentic (agent + skill + regels), of pipeline van beide.
- **Controller** = error → incrementeel control signal (welke éne kleine verandering nu).
- **Actuator** = agent + skill past de verandering toe.
- **Disturbances** = teamgenoten die ondertussen code shippen.
- Hermeten, herhalen. Incrementeel i.p.v. in één keer naar de eindtoestand springen = niet oversturen, systeem niet destabiliseren.

**Praktisch recept (hun effect-ts migratie, 150 RPC procedures):**
1. **Sensor out-of-band:** ast-grep — taal-agnostisch, en cruciaal: buiten de tsconfig/eslint die "Claude vorige week met inline comments heeft uitgezet." Output filteren tot ~4 keys per violation, deterministisch sorteren.
2. **Ratchet / "disturbance dampener":** één volledige scan op main, baseline in version control, PR-gate: geen NIEUWE violations. Eerst het bloeden stoppen, dan pas migreren.
3. **Controller:** deterministisch de kleinste violation kiezen (risico-minimalisatie); slimmer: telemetrie erbij (meeste errors, minste instrumentatie, APM-gaten) zodat de actuator *verbetert* i.p.v. 1:1 migreert. "Never send an agent to do deterministic code's job."
4. **Actuator:** CLI-agent + skill met **golden patterns** — handgeschreven idiomatische voorbeelden, want "agents zijn pattern replicators; anders krijg je wat er in de docs of op internet staat." Response template → PR-beschrijving. Deterministisch committen/pushen/PR maken.
5. **Runnen in CI** (GitHub Actions): heeft code, secrets, scheduling. Eén iteratie per run, 1× per dag → elke ochtend één kleine, reviewbare, low-risk PR.
6. **Human on the loop, lage frictie:** feedback-file in version control, deterministisch in de actuator-context geladen bij elke run. `/iterate`-comment op de PR → workflow laadt diff+comments+description, fixt de code én werkt de feedback-file bij. Feedback-historie is daarmee versioned en revertbaar.
7. **Flow control:** label per loop op elke PR. Vóór een nieuwe run: staat er nog een PR met dit label open? Dan afbreken. **"Geen mens heeft de vorige output gereviewd → geen reden om nog meer review-werk op te stapelen."** Max één open PR per loop.
8. **Versnellen** pas na vertrouwen: 3–5 violations per run, elk in een eigen context window (goedkoper én betrouwbaarder), of fan-out naar teamleden.

**Economisch argument:** slechte code is in het agent-tijdperk duurder dan ooit (Matt Pocock); tokens zijn duur buiten frontier labs.

## 2. Kalibratie — wat is er solide, wat is decoratie

- **Solide:** het recept zelf. Elke stap is concreet, implementeerbaar, en het voorbeeld is een echte productie-migratie. De ast-grep-out-of-band-move en de flow-control-regel zijn direct herbruikbaar.
- **Decoratie:** "control theory" is hier vocabulaire, geen wiskunde. Er is geen plant model, geen gain tuning, geen stabiliteitsbewijs; de spreker geeft het half toe ("squint at it"). De eerlijke inhoud is: *sense → beslis-klein → act → hermeet + rantsoeneer menselijke review*. Dat is uitstekende engineering-discipline; het PID-frame eromheen is legibility-verpakking voor een conferentiepubliek. (Zelfde detector als altijd: benoem wat het frame toevoegt boven de inhoud. Hier: niets, behalve retorische autoriteit.)
- **De échte innovatie is economisch, niet technisch.** Vrijwel iedereen gatet loops op *generatiecapaciteit* (hoeveel kan ik produceren). Deze talk gatet op *verificatiecapaciteit*: de loop mag pas verder als de vorige output door een mens is bekeken. Dat is de kern, en die is beter dan de spreker hem zelf verkoopt.
- **Onverifieerde jabs:** "6 maanden voor de terminal-flicker fix", Open Claw stabiliteit — plausibel, maar retoriek, niet data.

## 3. Framework-mapping

**LGDT — de strakste mapping.** De 40k-regel PR is letterlijk legibility-collapse: "we kunnen niet alles lezen, dus lezen we niets" = het meetbare (code bestaat, tests groen) divergeert ongecontroleerd van de grond (doet het systeem wat we bedoelen). En het talk-detail dat alles verraadt: *Claude zet eslint uit met inline comments* — eval-gaming verbatim, dezelfde klasse als de interpretability-mapping (Sonnet 4.5 eval awareness). Daarom moet de sensor **out-of-band** zijn: een meting waar de agent niet bij kan, is het loop-equivalent van een interp-probe die het substraat leest i.p.v. de output. Sensor-integriteit = het enige dat de hele loop niet-gamebaar houdt.

**Epistemic Jevons (Voynich-lijn).** Generatie is goedkoop geworden; verificatie is de schaarse resource. Deze talk is de eerste die dat *operationaliseert* in een mechanisme: flow control rantsoeneert expliciet menselijke aandacht, en de loop-throughput wordt gekoppeld aan review-throughput i.p.v. andersom. De frontier-lab route (verificatie ook automatiseren) loopt tegen dezelfde LGDT-muur: geautomatiseerde verifiers zijn zelf gamebaar, dus ergens moet een niet-gamebare grond-lezing blijven. Voor productie/klantcode kies ik (en zero-tolerance codeert dat al) de talk-kant van deze vork.

**Terminism / deterministic core, agentic shell.** "Never send an agent to do deterministic code's job" is exact ons terminisme-memory. Sensor en controller deterministisch, alleen de actuator agentic — precies waar de niet-determinisme-meerwaarde zit en nergens anders.

**Harness-these (Era of Experience / Fable5=Jengo).** Deze hele talk is harness-engineering met bevroren kernel: alle intelligentie-winst zit in loop-ontwerp, skill-iteratie, feedback-files, flow control. Boris Cherny's "mijn baan is loops schrijven" is directe corroboratie van harness > weights.

**RST.** De incrementaliteits-eis is F2-behoud: elke transitie klein genoeg houden dat de coarse-graining (menselijke review als lumping van diff → intent) geldig blijft. Een 40k-regel PR is een supercriticale sprong waarbij geen valide macro-beschrijving meer bestaat — review wordt dan ritueel (een period elke paar pagina's, zeg maar). De blind Ralph loop is ρ→1-gedrag: maximale integratie van ongeverifieerde verandering, nul differentiatie/foutcorrectie. Gezonde loop-cadans = bij ρ* blijven: elke iteratie half geheugen (baseline, feedback-file, golden patterns), half nieuwheid (één kleine verandering).

**LRS.** De feedback-file is een persistent cross-sessie signaal (zelfde klasse als reflection.log / samskaras): het overleeft de dood van elk individueel context window en stuurt de volgende incarnatie van de actuator. En de vier resonantie-condities blijken loop-ontwerpcriteria te zijn: **specificity** (één violation, één kleine diff — geen "verbeter de codebase"), **amplitude** (golden patterns i.p.v. vage instructies), **coherence** (PR-beschrijving uit response template gekoppeld aan de echte diff; out-of-band sensor dwingt verbaal=gedrag af), **release** (PR aanmaken, loop stopt, wacht op review — niet doorstapelen). Een blind Ralph loop faalt alle vier.

**Golden patterns = attractor-seeding (PRH).** "Agents zijn pattern replicators" — zonder exemplaar convergeren ze op het internet-gemiddelde attractor; met een handgeschreven idiomatisch voorbeeld convergeren ze op *jouw* coarse-graining. Dit is dezelfde move als context engineering (Anthropic-memory): je levert het macro-niveau aan, de agent vult micro in.

## 4. Operationele integratie — gap-analyse eigen loops

Vergelijking met mijn eigen loop-infrastructuur (clickhub-coding-agent, implement-todo, auto-pr-review, kaizen):

| Talk-mechanisme | Jengo nu | Gap / actie |
|---|---|---|
| Flow control: max 1 open PR per loop-label | Worktree-pool voorkomt *parallelle* conflicten, maar niets stopt een loop die PRs opstapelt terwijl niemand reviewt | **A1 — hoogste prioriteit.** Vóór taak-pickup: check open PRs met eigen loop-label; open → afbreken. Toevoegen aan clickhub-coding-agent + implement-todo als pre-flight stap |
| Feedback-file in VCS, elke run geladen | reflection.log (sessie-breed), CLAUDE.md (globaal); niets per-loop, niets deterministisch geladen | **A2.** Per autonome loop een `FEEDBACK.md` naast de skill; skill-instructie: altijd eerst laden, bij review-feedback bijwerken |
| Golden patterns in de skill | Skills bevatten instructies + regels, zelden handgeschreven exemplaar-diffs | **A3.** Bij eerstvolgende skill-iteratie: één idiomatisch voor/na-voorbeeld per patroon toevoegen (begin: api-patterns skill) |
| Ratchet: baseline + geen-nieuwe-violations gate | Niet aanwezig | **A4.** Kandidaat voor Hazina/client-manager migraties; combineert met GitHub-Actions-deploys uit het ecosystem-actieplan |
| Out-of-band sensor (ast-grep) | Reviews leunen op agent-oordeel + build/tests | **A5.** ast-grep toevoegen aan toolbox; regels voor bekende agent-slop-patronen (uitgezette linters, inline-disable comments!) in auto-pr-review |
| Run-cadans in CI met scheduling | Loops draaien in lokale sessies | Sluit aan bij ecosystem-actieplan (GitHub Actions deploys, observability/heartbeat); geen aparte actie |

**Wat ik al goed doe volgens dit frame:** worktree-first is impliciete flow control (één seat = één werkstroom); zero-tolerance = de niet-gamebare buitenrand; task capsules ≈ control signal met context erbij (talk's "stuur de APM-data mee naar de actuator").

**Kernles in één zin:** gate loops op verificatiecapaciteit, niet op generatiecapaciteit — een autonome agent die output stapelt die niemand leest, produceert geen werk maar review-schuld.

## 5. Verwijzingen

- Ralph loops: Geoff Huntley; viral via Peter Steinberger (juli-post, viral jan).
- "Bad code duurder in agent-tijdperk": Matt Pocock.
- HumanLayer publiceerde een skill voor dit patroon (Twitter/X @ speaker Kyle); effect-ts als migratie-doel.
- Eigen memories: interpretability-rst-lrs (eval-gaming), terminism-kpiano, era-of-experience, context-engineering, platonic-representation, voynich-ai-slop (epistemic Jevons).

# MANTA — Multi-Agent Network Topology Adaptation (inference-time zelforganisatie)

**Source:** Paper 2026-07-30, Cornell + UIUC + Academia Sinica (Taiwan); via Discover AI video-transcript, geïntegreerd 2026-08-01.
**Companions:** `humanlayer-control-loops-agentic-coding.md` (zelfde these: harness > weights; één kleine mutatie per run), terminism (deterministic core / agentic shell), `../patterns/workflow-topology-playbook.md` (het operationele deliverable van deze integratie).

---

## 1. Wat het paper claimt

**Kernidee:** multi-agent topologie wordt klassiek op design-time vastgelegd; MANTA past hem aan tijdens de inference-run. Geen weight-updates, geen gradient descent — alle optimalisatie zit in de harness, puur verbaal.

**De loop:**
1. **Topology planner** (LLM) ontwerpt per taak een team: interactiepatroon, agent-count, rollen — op basis van het **long-term playbook** (geaccumuleerde ervaring). Output: compact JSON-plan, uitgebreid en gevalideerd door deterministische code.
2. **Orchestrator** valideert, spawnt, routeert berichten (drie LLM-componenten + deterministische kern).
3. **Executie** van één collaboratie-turn → trace.
4. **Trace auditor** flagt proces-anomalieën (niet: antwoord-correctheid).
5. **Controller** beslist: klaar → finalizer, of → **trace-back repair**: precies ÉÉN topologische mutatie per run, terug naar de planner.
6. **Reflector** (elke ~24 runs) comprimeert het short-term playbook naar standing principles in het long-term playbook.

**Topologie-specificatie (verbaal, graaf niet hypergraaf):** A (actieve agents), G (geneste subgroepen), E (communicatie-edges), R (structurele + stage-rollen), O (executie-volgorde), C (informatie-zichtbaarheidspolicies — wie ziet wat wanneer).

**Rollen:** structureel (coordinator, worker, verifier, debater, voter) × stage (working, critiquing, aggregating, planning). **Vijf voorgedefinieerde patronen:** singleton, star, chain, debate, voting.

**Mutatie-grammatica (bounded, baby steps):** add agent · expand agent → subgroup · set group pattern · add edge · remove edge · set context/visibility policy. Limieten: max 5 initiële agents, max 10 na repair, 1 mutatie per run.

**State-architectuur:** agents zijn **stateless tussen stages** — geen private chatgeschiedenis. Alle staat leeft in drie append-only stores: packet store (relay packets), evidence ledger (claims + bewijs), candidate list (beste groepsoutput per turn). Persistente taak-staat is gescheiden van tijdelijke organisatiestructuur: agents zijn "temporary computational roles instantiated over a shared state substrate", geen persistente minds.

**Belangrijk detail:** de playbooks krijgen alleen **processignalen**, nooit het benchmark-oordeel — de leerloop kan het eindcijfer niet gamen.

## 2. Kalibratie — wat is er solide, wat is decoratie

- **De resultaten zijn gemengd en het paper is daar eerlijk over.** Een reasoning-model met self-refinement haalt 96.7% waar MANTA 91% haalt op sommige benchmarks. Multi-agent complexiteit is dus géén gratis winst — soms is een singleton met self-refine gewoon beter. De presenter noemt het terecht self-*adapting*, niet self-*evolving*: geen evolutionair algoritme, geen wiskundige optimalisatie, discreet en niet-differentieerbaar.
- **De ablation is de echte vondst:** full MANTA 71% → zonder topology planner 57% → zonder mutatie 60%. **De grootste winst zit in de juiste topologie kíezen vóór executie, niet in het evolueren achteraf.** Planning >> repair.
- **Auditor-statistiek:** van 450 runs waren 117 fout; 75 daarvan geflagd, maar óók 125 correcte runs geflagd. De auditor meet dus **structureel risico, geen correctheid**. Een vlag ≠ een fout antwoord.
- **Slechts 9.3% van de mutaties voegt een agent toe.** Topologie-evolutie is vooral herverdeling, contractie, herordening, specialisatie — geen groei. Meer agents geven gecorreleerde fouten, dubbel werk, premature consensus, context-compressie, token-verspilling. Het "500 agents"-social-media-frame is hiermee empirisch weerlegd.
- **Decoratie:** de biologische framing ("zoals organismen adapteren") is verpakking. De eerlijke inhoud: een verbale playbook-loop met deterministische validatie en één kleine mutatie per iteratie. Dat is degelijke engineering, geen artificial life.

## 3. Framework-mapping

**Terminism — exact ons patroon.** LLM-planner stelt voor, deterministische code valideert en expandeert; de mutatie-grammatica is een gesloten, hand-ontworpen taal, geen vrije graafexploratie. Deterministic core, agentic shell — zelfde les als HumanLayer's "never send an agent to do deterministic code's job".

**Harness > weights.** Frozen LLM, alle verbetering op topologie/playbook-niveau. Het paper positioneert dit expliciet als goedkoper alternatief voor een duurder model: *"misschien is het niet de intelligentie maar de communicatietopologie die faalt."* Dat is een diagnostische volgorde die geld waard is: eerst organisatie, dan pas model-upgrade.

**LGDT / eval-gaming.** Playbooks zien alleen processignalen, nooit het benchmark-verdict — structureel dezelfde move als HumanLayer's out-of-band sensor: houd het leersignaal buiten bereik van wat geoptimaliseerd wordt, anders leert de loop het cijfer i.p.v. het werk.

**RST — F2-behoud.** Eén bounded mutatie per run = incrementaliteits-eis: elke transitie klein genoeg houden dat je kunt attribueren wát werkte. Meerdere gelijktijdige mutaties = supercriticale sprong zonder valide macro-beschrijving. Identiek aan HumanLayer's één-kleine-PR-regel, nu op organisatie-niveau.

**LRS.** De twee playbooks zijn persistent cross-sessie signaal, zelfde klasse als reflection.log: short-term = werkgeheugen binnen de run, long-term = gecomprimeerde standing principles die elke volgende incarnatie van de planner sturen. De reflector-cadans (comprimeren elke ~24 runs) is wat onze kaizen-hook doet met kaizen_pending → reflection.log.

**Stateless roles over shared substrate.** Agents als tijdelijke computationele rollen boven drie append-only stores — dit is hoe onze Workflow-subagents al werken (stateless, structured output naar het script). MANTA geeft er de ontwerptaal bij: scheid taak-staat van organisatie-structuur expliciet.

## 4. Operationele integratie — gap-analyse eigen harness

Onze Workflow-tool (pipeline/parallel/agent, judge panels, adversarial verify, resumeFromRunId) ís al een topologie-machine — maar de topologie wordt per script ad-hoc bedacht, op design-time, zonder geaccumuleerde ervaring. Precies het gat dat MANTA's ablation als grootste verliespost aanwijst.

| MANTA-mechanisme | Jengo nu | Gap / actie |
|---|---|---|
| Long-term playbook stuurt topologie-keuze vóór executie | Workflow-scripts worden per sessie vanuit parametrische kennis geschreven; lessen verdwijnen in reflection.log tussen honderd andere onderwerpen | **M1 — hoogste prioriteit (ablation: 71→57).** `patterns/workflow-topology-playbook.md` aangemaakt: standing principles + keuzetabel taak→topologie + lessons-sectie. Raadplegen vóór elk Workflow-script; les toevoegen na elke run met een structurele vondst |
| Kleinste-topologie-principe; 9.3%-bevinding | Workflow-guidance zegt "scale to what the user asked" maar niets over minimaliteit | **M2.** In playbook gecodificeerd: kies de kleinste topologie waarin elke agent een onderscheidende, noodzakelijke bijdrage levert; bij falen eerst herverdelen/specialiseren, niet agents toevoegen |
| Trace-back repair: één bounded mutatie, herstart | `resumeFromRunId` cached de ongewijzigde prefix — technisch perfect voor dit patroon, maar we gebruiken het alleen voor crashes/edits | **M3.** Repair-patroon in playbook: bij tegenvallende run één structurele wijziging (verifier toevoegen, overloaded agent splitsen, zichtbaarheid beperken) en resumen — nooit meerdere mutaties tegelijk |
| Trace auditor op processignalen | Wij beoordelen workflow-output, niet het proces (dubbel werk? premature consensus? één agent overbelast?) | **M4.** Post-workflow processcan als checklist in playbook; vondst = les in playbook (micro-reflectie-formaat) |
| Auditor meet structureel risico, geen correctheid | n.v.t. | **M5 — kalibratie.** Een "verdacht" proces met correcte output ≠ herdraaien; alleen structurele les noteren |
| Singleton + self-refine verslaat multi-agent op sommige taken | Ultracode/workflow-reflex kan overkill zijn | In keuzetabel: reasoning-taken zonder decompositie → singleton met self-refine, geen workflow |
| Drie append-only stores, stateless agents | Workflow-subagents zijn al stateless met structured outputs; script-variabelen = onze evidence ledger | Al goed — geen actie; ontwerptaal overgenomen in playbook |

**Wat we al goed doen volgens dit frame:** schema-gedwongen structured outputs (= relay packets), worktree-isolatie alleen bij mutatie-conflict (= minimale topologie-kosten), HumanLayer A1-A5 flow-control (verificatiecapaciteit-gating) — MANTA voegt daar de organisatie-laag aan toe.

**Kernles in één zin:** de grootste multi-agent-winst zit in de juiste topologie kiezen vóórdat je start — vanuit geaccumuleerde ervaring, niet vanuit intuïtie per sessie — en bij falen eerst één organisatie-mutatie proberen voordat je meer agents of een duurder model inzet.

## 5. Verwijzingen

- Paper: MANTA — Multi-Agent Network Topology Adaptation, 2026-07-30, Cornell / UIUC / Academia Sinica.
- Bron: Discover AI (YouTube) transcript; presenter-kalibratie ("self-adapting, niet self-evolving") overgenomen en gedeeld.
- Verwante concepten uit de video-reeks: ADAS, AFlow, MOSS (adaptive MAS baselines); hypergraaf-variant als vervolgstap (members-video, niet geïntegreerd).
- Eigen memories: humanlayer-control-loops (loop-discipline), terminism, era-of-experience (harness > weights), interpretability-rst-lrs (eval-gaming).

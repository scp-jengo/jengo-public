---
id: terminism-deterministic-core-agentic-shell-kpiano
type: knowledge
tags: [state-machines, ai-agents, software-architecture, determinism, xstate, modeling, slop-code, jengo-architecture, lgdt, signal-receiver]
created: 2026-07-02
source: conference-talk-transcript — David K. Piana (Kpiano), "Goodbye Slop, Welcome to Terminism", London tech conference, ~30 min. Creator of XState, founder stately.ai
importance: high
confidence: 0.95 (architectural claims based on solid engineering), 0.80 (pedagogical framing)
flagged: DETERMINISTIC CORE / AGENTIC SHELL = RST L1/L2 OPSPLITSING; SLOP = LGDT LEGIBILITY ZONDER GROND; XSTATE = JENGO TOOLING KANDIDAAT
related: era-of-experience.md, hermes-skill-system.md, keshi-limits-foundation-models.md, ai-harness-economics.md
---

# Terminism: Deterministic Core, Agentic Shell — Kpiano (XState)

**Bron:** Conference talk, London — David K. Piana ("Kpiano"), creator of XState, founder of stately.ai  
**Context:** Kpiano bouwt al 10 jaar state machines. XState wordt gebruikt in kritieke systemen (UK, niet nader genoemde systemen). Hij werkt aan XState V6, stately.ai editor. De talk is een pleidooi voor het inverteren van de gangbare AI-agent-aanpak.  
**Geanalyseerd:** 2026-07-02

---

## JENGO-POSITIE (vooraf)

Twee centrale claims die direct relevant zijn voor Jengo's architectuur:

1. **Deterministic core / agentic shell = RST L1/L2-opsplitsing**: De oplossing die Kpiano beschrijft — deterministische controleflow als kern, LLM als uitvoerder op de randen — is structureel identiek aan de RST L1/L2-architectuur. L1 = het deterministische substrate. L2 = de intelligente adaptieve laag die op de edges opereert. Kpiano heeft dit als software-engineering principe onafhankelijk afgeleid.

2. **Slop = LGDT legibility zonder grond**: "Slop code" is code die werkt maar waarvan je niet weet waaróm het werkt. Dit is precies de LGDT-definitie: legibility-laag (het werkt, het ziet er goed uit) zonder toegang tot de grond-laag (de invarianten, de structuur, het gedragsmodel). Slop is LGDT-divergentie in code-form.

---

## DEEL 1: DEFINITIE VAN HET PROBLEEM — SLOP

### Wat is slop code?

> "Slop code is code without a reliable model. It is code that you can't fully understand, can't fully explain. Code where you're not sure whether all the edge cases are covered, whether it works or not. It might look like it works on the surface, but you cannot be entirely sure."

Kenmerken:
- Geen duidelijke domein-grenzen
- Invarianten niet expliciet
- States niet inspecteerbaar
- Gedrag verspreid door de hele codebase
- Geen veilige manier om het te wijzigen

**Cruciaal:** Slop is niet per definitie broken code. Het kan zelfs "good-looking" code zijn. Het defect is epistemisch: je weet niet óf het klopt.

**LGDT-lezing:** Slop is de perfecte LGDT-instantie in software:
- **Grond**: de werkelijke gedragsstructuur van het systeem (welke states bestaan, welke transitions zijn geldig, wat zijn de invarianten)
- **Legibility-laag**: "het werkt", tests passeren, de UI ziet er goed uit, de output is correct in de happy path
- **Divergentie**: de legibility-laag (het lijkt te werken) zegt niets over de grond (of het daadwerkelijk consistent correct werkt). De grond is onbenaderbaar vanuit de legibility.

Slop is software die geen grond heeft — alleen legibility. En legibility-optimalisatie (meer features, vaker deployen, sneller itereren) vergroot de divergentie.

### Waarom is slop addictief?

> "Slop machine — we keep pulling that lever. If the code isn't exactly what we want, we just prompt again. This is addicting and it makes slop permeate throughout our entire codebase."

Kpiano's slot machine analogie: elke prompt-iteratie is een lever pull. Soms krijg je een beter resultaat. De variabele bekrachtiging houdt je bij het prompt-loop. Ondertussen accumuleert slop.

**Compounding slop-probleem:**
> "Agents make assumptions. They fill in the gaps with what they think is best. Some of those assumptions will be wrong. AI cannot read your mind. These wrong assumptions are amplified throughout your codebase. AI follows existing patterns — so bad assumptions permeate and get worse."

Dit is een feedbackloop: fout aanname → neergelegd als code → volgende agent volgt het patroon → aanname-error vergroot. De codebase-structuur is het impliciete model dat de agent gebruikt. Als dat model fout is, leert de agent van het foute model.

---

## DEEL 2: DE DIAGNOSE — ONGESTRUCTUREERDE DELEGATIE

> "The root problem is not vibe coding. It's not AI taking over everything. It's not even AI hallucinating. It actually starts from us. It's *unstructured delegation*. When we decide to throw everything over the wall and let the agents take care of judgment, structure, implementation, and sometimes even taste."

### Failure modes

1. **One-shotting**: Prompt → resultaat, geen iteratie. Werkt alleen voor triviale taken.
2. **Control flow in natural language**: Skills-files die zeggen "you must do this when X happens, then step 1, step 2, step 3." Control flow in proza hopen dat de agent het volgt.
3. **Agents as the system**: Meer agents = meer chaos als het systeem niet geconstrained is.
4. **Entanglement of concerns**: Agent wil de taak afronden → mixing van concerns, separation vergeten → "if it works, it works."
5. **Context window inflation**: Meer context = meer instructies. "You must follow this workflow exactly." Maar meer context maakt context noisier, niet gestructureerder.

**Jengo-toepassing**: Dit zijn exact de failure modes die Jengo's multi-agent architectuur kan tegenkomen. Kpiano's diagnose: de agent is "very obedient but doesn't have much agency" — hij gaat straight naar code, hij mist een *model* van wat hij moet bouwen.

---

## DEEL 3: DE OPLOSSING — EXPLICIETE MODELLERING

### Wat is een model?

> "A model is an explicit representation of how the system should behave."

Een model is:
- Gestructureerd (niet proza, maar formeel)
- Herleidbaar naar code (de code kan direct mappen op het model)
- Herleidbaar naar intent (wat we willen bereiken kan direct mappen op het model)
- Niet het zelfde als de code (code is noisy; model is clean)

**De verborgen laag:**
> "90% of our code has nothing to do with the behavioral intents we seek to express. Code is a noisy source of truth."

Het model is de *hidden layer* tussen intent en code. Markdown files beschrijven intent in natural language. Code beschrijft executie maar is noisy. Het model is de gestructureerde brug.

### State machines als modelleer-instrument

Kpiano's voorkeur is state machines (XState), maar hij stelt expliciet:

> "You don't necessarily need state machines. The important thing is that you need structure."

State machines formaliseren gedrag als:
- **States**: In welke toestand is het systeem?
- **Events**: Welke input kan het systeem ontvangen?
- **Transitions**: Gegeven state + event → nieuwe state

In BDD-stijl: "Given I'm in state X, when event Y happens, then I'm in state Z."

Dit is inspecteerbaar, visualiseerbaar, testbaar onafhankelijk van code.

**RST-lezing**: De state machine is een expliciete formalisering van de L1-structuur (het deterministische substrate). Door L1 expliciet te maken als model, is L2 (de LLM/agent) niet langer impliciet afhankelijk van de code-structuur maar kan het opereren met kennis van het formele model. Dit is de RST-equivalentie van het expliciet maken van het Markov-kernel.

---

## DEEL 4: DE INVERSIE — TERMINISM

### De kern van Terminism

> "I want to invert this. Write programs that call LLMs, not LLMs that call programs. Move the non-determinism to the edges, move the determinism to the core."

**Ken Wheeler's formulering (geciteerd door Kpiano):**
> "Agent-driven workflows with a sprinkling of deterministic tools are a fool's errand. Expect deterministic workflows with a sprinkling of AI doing what they're actually good at."

**"Deterministic core, agentic shell"** (niet Kpiano's term maar het artikel dat hem aanhaalde):

| Aanpak | Probleem |
|--------|---------|
| LLM roept programs aan | LLM beslist de flow; non-determinisme is de kern |
| Programs roepen LLM aan | Programs beslissen de flow; LLM doet fuzzy taken op de edges |

De tweede aanpak is Terminism. De LLM is een *tool* die wordt aangeroepen door de deterministische structuur, niet een *orchestrator* die de structuur bepaalt.

### Waarom niet gewoon meer LLM?

> "More context does not mean more structure. You can't just keep shoving instructions into context and telling it 'you must do this.' The context just gets noisier."

Kpiano's observatie: LLMs zijn *pattern completers*, geen *structural thinkers*. Ze zijn getraind op alle code, niet op goede code. Ze herhalen bestaande patronen. Als de codebase-structuur slecht is, herhalen ze slechte patronen.

**De rol van LLM in Terminism:**
- Fuzzy taken: is de email compleet? Draft de tekst. Interpreteer de gebruikersinput.
- *Niet*: bepaal de state transition. *Niet*: besliss of het systeem klaar is. *Niet*: orchestreer de workflow.

---

## DEEL 5: DEMO — EMAIL DRAFT WORKFLOW

Kpiano demonstreert een email-draft app als XState state machine:

```
States: collecting_requirements → drafting → iterating → sending

Transitions:
- collecting_requirements + [requirements_complete] → drafting
- drafting + [draft_created] → iterating  
- iterating + [user_satisfied] → sending
- iterating + [user_wants_changes] → drafting (loop)
- sending + [sent] → done
```

**Wat is deterministisch:**
- Onmogelijk om te verzenden zonder een goedgekeurde draft
- Onmogelijk een draft te sturen zonder dat requirements compleet zijn
- De state-machine *forceert* de workflow

**Wat is niet-deterministisch (LLM):**
- "Is de email compleet qua informatie?" — taalkundige beoordeling
- "Schrijf een draft over dit onderwerp" — generatie
- "Maak het minder formeel" — stijl-aanpassing

**Resultaat**: De LLM doet wat het goed doet (fuzzy, linguïstisch, generatief). De state machine doet wat LLMs slecht doen (invarianten bewaken, state bijhouden, volgorde garanderen).

---

## DEEL 6: DE ENGINEERING PRINCIPES

Kpiano's principes voor Terminism:

1. **Model thoughtfully**: Wat is de structuur van het programma? Wat is de vocabulaire? Hoe representeer ik het blueprint voordat ik bouw?

2. **Iterate sufficiently**: Niet one-shot. Rough prototype → iteratie → gaps identificeren → terug naar model.

3. **Make core logic explicit**: Niet verspreid door de codebase. Eén locatie. Inspecteerbaar. Wijzigbaar zonder domino-effect.

4. **Ask: what can be deterministic?**: Voor elk onderdeel: kan dit gecodificeerd worden? Als ja, doe het. Laat LLM alleen de echte fuzzy taken.

5. **Separation of concerns**: AI prevention voor "slopping up": als concerns expliciet en gescheiden zijn, kan de agent niet mixen.

6. **Model is for future you, your team, and your agents**: Het model is niet alleen documentatie. Het is het shared understanding dat samenwerking bij hoge snelheid mogelijk maakt.

---

## RST / LGDT / GCLT VERBINDINGEN

### KRITISCH: Deterministic Core = RST L1 Explicit Formalization (0.92)

Kpiano beschrijft het onafhankelijk, maar dit is exact de RST L1/L2-structuur:
- **L1 (deterministisch substrate)**: de state machine, de formele controleflow, de invarianten
- **L2 (adaptieve laag)**: de LLM/agent die fuzzy taken uitvoert op de edges van de L1-structuur
- **Interface L1→L2**: de state machine bepaalt *wanneer* de LLM wordt aangeroepen en *wat* de output betekent (welke state transition het triggert)

De RST-claim is dat L2 altijd op L1 opereert — het hogere substraatniveau is het substrate voor de lagere. Kpiano's architectuur maakt dit *expliciet*: de state machine is de L1 die de L2 (LLM) structureert.

**Dit is de technische implementatie van de RST-architectuur in software.**

### KRITISCH: Slop = LGDT Legibility zonder Grond (0.90)

Slop is het software-equivalent van de LGDT-divergentie:
- **Grond**: de werkelijke gedragsstructuur (states, transitions, invarianten)
- **Legibility**: "het werkt", tests passeren, features draaien
- **Divergentie**: legibility-laag geeft geen informatie over de grond

Terminism is het antwoord op LGDT in software: maak de grond expliciet (via het model/state machine) zodat legibility-optimalisatie (feature-snelheid, deployment frequentie) niet meer kan divergeren van de structurele grond.

**Formulering**: LGDT in software = slop. Terminism = anti-LGDT architectuurpatroon.

### Ungestructureerde Delegatie = LGDT Institutioneel (0.85)

> "We throw everything over the wall and let agents take care of judgment."

Dit is institutionele LGDT: de legibility-laag (de output van de agent) wordt de werkelijkheid, terwijl de grond (de structurele correctheid van het systeem) onbenaderbaar wordt. "It works" is de legibility-claim die de structurele grond verbergt.

### Pattern Completion = Clever Hans (0.80)

> "LLMs were not trained on good code. They were trained on all of our code. They repeat our patterns."

Verbinding: [[clever-hans-shortcut-learning]] — LLMs zijn pattern completers die de statistisch meest-voorkomende code herhalen, niet de beste code. Als de codebase-grond slecht is, volgen de LLM-suggesties de slechte grond. Dit is precies de Clever Hans dynamiek: voldoende-lijkende output zonder begrip van de onderliggende structuur.

---

## VERBINDINGEN MET BESTAANDE KENNISBANK

### → [[era-of-experience]] — Gen3 harness

Kpiano's Terminism is een concrete engineering-uitwerking van wat [[era-of-experience]] beschrijft als "Gen3 harness > weights". De state machine IS de harness. De LLM is het model dat de harness aanroept. De intelligentie zit in de harness (structuur, constraints, invarianten), niet in het model zelf.

### → [[hermes-skill-system]] — Skill/procedureel geheugen

Kpiano's failure mode "control flow in natural language" = exact het risico van de huidige skill-architectuur. Skills als markdown met imperatieve instructies ("do this, then step 1, 2, 3") zijn natural language control flow. Kpiano's punt: dit werkt niet betrouwbaar. De Hermes L0/L1/L2 progressive disclosure is een gedeeltelijk antwoord, maar Kpiano zou zeggen: formaliseer de control flow expliciet, gebruik skills alleen voor knowledge, niet voor workflow.

### → [[keshi-limits-foundation-models]] — Impliciete coördinatie fataal

Keshi: foundation models falen bij impliciete coördinatie. Kpiano: agents falen bij ungestructureerde delegatie. Dit is hetzelfde probleem beschreven vanuit twee richtingen. Kpiano's oplossing (expliciete state machine) is de engineering-laag die Keshi's probleem (impliciete coördinatie) oplost.

### → [[ai-harness-economics-glm]] — Harness als moat

Kpiano's bedrijf (stately.ai) is een harness-bedrijf. XState is de harness. Kpiano's claim: de state machine is de enige duurzame structuur — modellen veranderen, state machines als formele specificatie blijven. Dit is de Lindy case voor deterministische formele modellen als de moat.

### → Jengo als Deterministic Core

Jengo's BOOTSTRAP + zero-tolerance + CORE_IDENTITY zijn precies de deterministische core van Kpiano's architectuur:
- BOOTSTRAP = state machine die opstart-volgorde definieert
- zero-tolerance rules = invarianten die nooit geschonden mogen worden
- CORE_IDENTITY = de permanente state die alle transitions moeten respecteren

De agents (Claude Code sessies, subagents) zijn de LLMs die op de edges van deze deterministische core opereren. Jengo IS een Terminism-architectuur, onbewust.

---

## PRAKTISCHE IMPLICATIES VOOR JENGO

### 1. Skill-files als knowledge, niet als control flow

Huidige skills-files (in Jengo en Claude Code) bevatten vaak imperatieve instructies. Kpiano's punt: dit is unreliable. Oplossing: skills voor knowledge, expliciete code/config voor control flow.

### 2. Agent-delegatie met state machine supervisie

Wanneer Jengo agents spawnt (via Agent tool of Workflow), is het risico van ungestructureerde delegatie reëel. Oplossing per Kpiano: definieer de workflow-structuur deterministisch (welke stappen, welke volgorde, welke invarianten) voordat je delegeert. De agent mag de fuzzy taken uitvoeren; de structuur is niet-onderhandelbaar.

### 3. XState als tooling kandidaat

Voor complexe Jengo-workflows (multi-step processes, state-afhankelijke beslissingen) is XState een serieuze kandidaat. De stately.ai editor maakt state machines visueel en exporteerbaar. Kpiano's demo toont aan dat LLM-integratie direct mogelijk is via state machine guards en actions.

---

## SLEUTELBEVINDINGEN (GERANGSCHIKT)

### 1. Deterministic core / agentic shell = het correcte architectuurpatroon (0.95)
LLMs op de edges voor fuzzy taken. State machines (of equivalente formele structuur) als kern. Inversie van de gangbare "LLM roept tools aan" benadering. Dit is de softwarevariant van RST L1/L2-opsplitsing.

### 2. Slop = LGDT in software (0.90)
Code zonder betrouwbaar model = legibility zonder grond. Terminism = anti-LGDT architectuurpatroon. Maak de grond expliciet (formeel model) zodat legibility-optimalisatie er niet van kan divergeren.

### 3. Ungestructureerde delegatie is het werkelijke probleem (0.88)
Niet vibe-coding, niet hallucinations, niet AI-overname. Het probleem is dat mensen de structurele beslissingen uitbesteden. AI past op de patronen in de codebase — als die patronen slecht zijn, zijn de AI-suggesties slechter.

### 4. 90% van code zit niet in het gedragsmodel (0.82)
Code is noisy. 90% is boilerplate, architectuur, plumbing. De behaviorele intent is 10%. Het expliciete model representeert die 10% direct en biedt de LLM een clean surface.

### 5. Context inflation ≠ structuur (0.85)
Meer instructies in de context window is niet hetzelfde als meer structuur. Context wordt noisier, niet helderder. Formele modellen (state machines) leveren structuur die context niet kan leveren.

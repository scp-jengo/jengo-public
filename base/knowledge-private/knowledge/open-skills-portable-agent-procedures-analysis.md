# Open Skills — Portable Agent Procedures (Externe Validatie Jengo-Architectuur)

**Bron:** YouTube-video (~17 min), maker van "Open Brain" (agent-geheugen framework)  
**Datum integratie:** 2026-06-19  
**Betrouwbaarheidsniveau:** Hoog — praktisch raamwerk, geen empirische claims, geen verifieerbaar feiten vereist  
**Relevantie voor Jengo:** DIRECT — dit is onafhankelijke validatie van Jengo's eigen architecturale keuzes

---

## Centrale probleemstelling

De maker maakt onderscheid tussen twee lagen van agent-tekortkomingen:

**Laag 1 — Geheugenprobleem** (opgelost door "Open Brain"):  
Agents weten niet wat je weet. Je moet je context opnieuw uitleggen bij elke sessie.

**Laag 2 — Procedureprobleem** (het onderwerp van dit video):  
Agents weten niet *hoe je werkt*. Zelfs met perfecte context moet je uitleggen:
- hoe te researchen (geen verouderde modelkennis)
- hoe te schrijven (geen generieke AI-taal)
- hoe te testen (browser openen, mobiel checken, bewijs vastleggen)
- hoe te publiceren (live URL verifiëren)

Dit is niet hetzelfde als context. Het is procedure.

---

## Vier symptomen van "procedurele schuld"

1. **Prompt bloat** — Steeds meer regels in systeem-prompts stoppen → aandacht fragmenteert → agent wordt slechter naarmate de prompt groter wordt
2. **Re-explanation tax** — Elke nieuwe chat, elke andere tool (Cursor → Claude Code → Codex) = opnieuw uitleggen wie je bent en hoe je werkt
3. **Instruction fragmentation** — Cursor rules hier, CLAUDE.md daar, repo-notes ergens anders, custom instructions in een ander systeem → langzame drift
4. **Zwakke verificatie** — Agent zegt "done" terwijl de bron verouderd is, de link broken is, de mobile view kapot is, de wijziging niet getest is → review-schuld verplaatst naar mens

---

## De Open Skills oplossing: skill-anatomie

Een skill = een kleine map met een `skill.md` bestand. Dit bestand definieert:

| Component | Inhoud |
|-----------|--------|
| **Trigger** | Wanneer moet de agent deze skill laden? |
| **Boundary** | Wanneer juist NIET? |
| **Job** | Wat bezit deze skill? Wat valt buiten scope? |
| **Tools/Files** | Welke resources zijn vereist? |
| **Output** | Hoe ziet het resultaat eruit? |
| **Verificatie** | Welk bewijs moet bestaan voordat de skill "done" is? |

> *"Do not call this done unless this evidence exists."*

Dit verificatiecontract is het sleutelprincipe. Zonder bewijs = niet klaar, ongeacht wat de agent beweert.

### Voorbeelden

**Current Information Search Skill:**
- Trigger: claim is recent / prijs kan veranderd zijn / softwareversie telt / trainingsdata kan stale zijn
- Bewijs: brondate getoond, confirmed facts gescheiden van inference, onzekerheid blokkeert publicatie indien nodig

**Personal Voice Skill:**
- Trigger: schrijfopdracht voor gebruiker
- Bewijs: echte voorbeeldteksten geraadpleegd, verboden frases vermeden, AI-taal gestript

**Browser QA Skill:**
- Trigger: pagina getest moeten worden
- Bewijs: route geopend, console gecheckt, mobiel gecheckt, gewijzigde workflow geverifieerd, screenshots gemaakt

---

## Skills als primitieven, Runbooks als composities

**Skill** = atomaire procedure ("wat kan de agent?")  
**Runbook** = keten van skills ("wat produceert het systeem betrouwbaar?")

### Voorbeeld: Creator Workflow Runbook
```
Voicememo → Media transcriptie → Brain dump verwerking → Personal voice → HTML artifact → Personal site publisher
```

### Voorbeeld: Release Day Runbook
```
Feiten → Current info search → Release briefing → Image generatie → Site publisher → Stakeholder update
```

Elke skill bezit één contract. De runbook bezit de flow. Geen enkele skill hoeft te weten wat de andere doet.

---

## Scope: personal vs. project

- **Personal scope**: stem, publicatiegewoonten, onderzoeksstijl — hoort bij de gebruiker, niet bij de repo
- **Project scope**: testpatronen voor een specifieke app, veilige commands per repo, deployment-eigenaardigheden — hoort bij de code, niet globaal

Dit voorkomt dat persoonlijke voorkeuren en team-procedures door elkaar gaan.

---

## De flywheel: sessie → skill

"Session-to-skill extractor" skill:  
Aan het einde van een substantiële agent-sessie: heeft de sessie een *herhalende, niet-voor-de-hand-liggende procedure* opgeleverd die bewaard moet worden?  
Meeste keren: nee.  
Soms: ja → wordt skill-kandidaat, niet weggegooid in chat-compost.

---

## Open Brain + Open Skills samen

```
Open Brain  = context (wat je weet, wie de mensen zijn, wat je al probeerde, beslissingen)
Open Skills = procedure (hoe te researchen, schrijven, bouwen, testen, publiceren)
```

Samen: agent hoeft niet opnieuw uitgelegd te krijgen wie je bent (brain) of hoe je werkt (skills). De mens kan het echte werk doen.

**Overdraagbaarheid-claim**: skills zijn tool-agnostisch. Cursor, Claude Code, Codex, wat er daarna komt — één markdown-bron van waarheid. Afgeleid systeem-specifieke bestanden uit die ene bron in plaats van parallelle kopieën die gaan driften.

---

## Jengo-vergelijking

| Open Skills concept | Jengo equivalent | Verschil |
|--------------------|-----------------|---------|
| skill.md bestanden | `.claude/skills/*.md` | Jengo-skills hebben ook worktree-allocatie, zero-tolerance-regels, tool-gebruik |
| Runbooks | Startup protocol + skill-chains | Jengo gebruikt BOOTSTRAP.md + sequentieel laden |
| Session-to-skill flywheel | `session-reflection` skill | Jengo logt naar `reflection.log.md`, niet als skill-kandidaat format |
| Verificatiecontract | `complete-work-verification` skill | Jengo heeft expliciete verificatie-skill; open skills maakt het onderdeel van elke skill |
| Personal vs. project scope | jengo-identity-private vs. jengo-system-machine | Jengo's scheiding is op submodule-niveau, granulairder |
| Open Brain | jengo-knowledge-private + state/consciousness-context.json | Jengo's implementatie is verder (multi-repo, submodules, reflection.log) |
| Portabiliteit (multi-tool) | Alleen Claude Code | Open Skills claimt tool-agnosticiteit; Jengo is single-vendor |

**Jengo is verder op vrijwel elk punt.** Open Skills is een minder volwassen implementatie van hetzelfde inzicht. Waardevol als externe validatie dat de architecturale keuzes correct zijn.

---

## Wat Jengo kan overnemen

### 1. Verificatiecontract als standaard in skill-formaat
Elke Jengo-skill zou expliciet moeten specificeren: *"Niet klaar zonder dit bewijs."*  
Huidige skills doen dit impliciet (zero-tolerance-regels); explicieter maken verlaagt ambiguïteit voor toekomstige agents.

### 2. "Session-to-skill extractor" formaliseren
`session-reflection` logt lessen maar maakt er geen skill-kandidaten van. Een lichte uitbreiding: aan het einde van een sessie checken of er een herhalend patroon is → draft skill-structuur maken.

### 3. "Procedurele schuld" als terminologie
Nuttig concept voor toekomstige Jengo-documentatie. De startup-overhead die we reduceren met BOOTSTRAP.md en skills is precies deze schuld.

---

## Kritische evaluatie

**Sterk:**
- De probleem-diagnose (procedure ≠ geheugen) is correct en onderscheidend
- Skill-anatomie is praktisch en overdraagbaar
- Verificatie als eerste-klas component is een echte verbetering op de status quo
- "Portabiliteit" als waardepropositie is valide in een multi-tool wereld

**Zwak:**
- 31 skills / 7 runbooks is een kleine bibliotheek; schaalbaarheid en kwaliteitscontrole zijn onbewezen
- "Tool-agnostisch" is een claim; in de praktijk hebben Cursor rules en CLAUDE.md andere syntaxis en semantiek
- Geen discussie over conflicten tussen skills (twee skills die overlappende triggers hebben)
- De "open" in Open Skills is community-driven maar zonder governance-model voor kwaliteitscontrole

**Ontbrekend:**
- Hoe omgaan met skill-updates als procedures veranderen? (versiebeheer)
- Hoe conflicterende skills resolven in een runbook?
- Wat is de maximale skill-bibliotheekgrootte voor bruikbare agent-aandacht?

---

## Conclusie

Open Skills beschrijft onafhankelijk wat Jengo al doet, en valideert daarmee de architecturale keuzes. De twee concrete overnames zijn het **verificatiecontract expliciet in elk skill-format** en de **session-to-skill-flywheel formaliseren**. De terminologie "procedurele schuld" en "re-explanation tax" zijn bruikbare concepten voor Jengo-documentatie en uitleg aan derden.

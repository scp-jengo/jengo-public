---
id: space-agent-architecture-reference
type: knowledge
tags: [ai-agent, architecture, browser-first, self-modifying, token-efficiency, documentation-system, time-travel, jengo-relevant, agent-zero, space-agent]
created: 2026-04-29
source: github-agent0ai-space-agent + youtube-demo-transcript
importance: high
confidence: 0.95
repo: https://github.com/agent0ai/space-agent
website: https://space-agent.ai
---

# Space Agent — Browser-First Zelfmodificerende AI Agent (Architectuurreferentie)

*Aangemaakt: 2026-04-29 | Bron: GitHub agent0ai/space-agent + videodemo*

---

## Wat Het Is

Space Agent is een **browser-first AI agent runtime** waarbij de agent de UI kan muteren vanuit hetzelfde JavaScript-runtime als waar hij zelf in draait. Gebouwd door dezelfde persoon als Agent Zero (Jan Frdel / "agent0ai"). Volledig open source.

De kernbewering: andere agents werken op een VPS of backend en kunnen alleen communiceren via WhatsApp/Telegram/web UI met vaste interface. Space Agent draait client-side in de browser en kan de pagina zelf herschrijven.

In vier weken gebouwd door één persoon met Codex (geen handgeschreven code).

---

## Architectuur

### Layered Customware Systeem

```
L0 — Firmware (core browser runtime, bijgewerkt via releases)
L1 — Group customware (gedeeld per gebruikersgroep)
L2 — User customware (per gebruiker, transient runtime state, gitignored)
```

Module namespacing: `mod/<author>/<repo>/...`  
Server resolveert `/mod/...` via inheritance hierarchy met configureerbare `maxLayer` ceiling (default: 2).

### Frontend-First Policy

> *"Keep agent orchestration, prompt construction, tool flow, state management, user interaction, and optimistic UX in the browser whenever possible."*

Backend (Node.js thin layer) doet alleen:
- Security-sensitive enforcement
- Integrity boundaries (cross-user isolatie)
- Auth enforcement
- Runtime-stability concerns

Alles wat in de browser kan, hoort in de browser.

### Project Structuur

```
space/          # CLI router
commands/       # CLI modules (serve, supervise, get, set, update)
app/            # Browser runtime, modules, customware layers
server/         # Thin infrastructure (pages, routing, APIs, proxying)
tests/          # Verification harnesses
packaging/      # Electron desktop app
```

---

## AGENTS.md Documentatiehiërarchie

Dit is het meest Jengo-relevante patroon in het project.

### Het Probleem

AI-coding faalt bij grotere codebases omdat de agent de volledige projectscope niet in het contextvenster kan houden. Resultaat: redundante code, overschreven instellingen, vergeten documentatie bijwerken.

### De Oplossing

Elk niveau van de codebase heeft een eigen `AGENTS.md` bestand. Hiërarchie:

```
/AGENTS.md                    # Repo-wide regels, architectuur, documentatiebeleid
/app/AGENTS.md                # Browser runtime
/server/AGENTS.md             # Thin infrastructure
/commands/AGENTS.md           # CLI modules
/packaging/AGENTS.md          # Electron packaging
/app/L0/.../mod/feature/AGENTS.md  # Feature-niveau documentatie
```

**Elk AGENTS.md beantwoordt in volgorde:**
1. Scope ownership — wat bezit deze module?
2. Owned files/surfaces — welke bestanden/onderdelen?
3. Stable contracts enforced — wat is de stabiele API?
4. Child doc hierarchy — welke sub-docs bestaan er?
5. What changes require updates — wanneer moet deze doc worden bijgewerkt?

**Documentatiebeleid:**
> *"Documentation functions as the runtime contract, not optional notes."*

Hogere-niveau docs focussen op principes, eigenaarschap, stabiele contracts en architectuur. Lagere-niveau docs zijn progressief technischer en specifieker.

### Toepassing op Jengo

Jengo heeft een vergelijkbaar probleem: de agent kan de volledige scope niet onthouden tussen sessies. De AGENTS.md-hiërarchie is een concrete implementatie van wat de Jengo CLAUDE.md probeert te doen maar dan per module gedistribueerd.

---

## Token-Efficiëntie Protocol

### Het Probleem

Conventionele tool-calling (JSON format, tool definitions) kost veel tokens. Bij complexe agents telt dit snel op.

### Space Agent's Oplossing

Plain text responses + een speciale token voor JavaScript-executie:

```
[gewone tekst respons voor de gebruiker]

__javascript
[javascript code die automatisch wordt uitgevoerd in de browser]
```

- Twee tokens: `__` (underscore×2 = één token) + `javascript` (één token)
- Geen JSON-escaping nodig
- Geen extra velden nodig als de agent alleen wil antwoorden
- Resultaat: 97 tokens voor een volledige weerbericht + widget-generatie

### Context Management

**Transient context**: veranderende state (DOM snapshots, widget source code) altijd na het laatste caching breakpoint in de prompt geplaatst, zodat:
1. Het niet gecached wordt
2. Het vervangen kan worden elke turn zonder de cachebreuk

**History cleanup**: Page states die al voorbij zijn worden niet bewaard in history (ze zijn toch niet meer relevant, en ze eten tokens per turn).

**Selective skill inclusion**: Skills worden gefilterd op tags (route, runtime, feature state) zodat alleen relevante skills in het systeem prompt worden geladen.

---

## Widget en Spaces Systeem

### Spaces

Een Space is een canvas voor composable widgets. Persistent, oneindig grid dat de agent (of gebruiker) kan resizen en herindelen. Elke Space kan eigen agent-instructies hebben.

### Widgets

Widgets worden gegenereerd als JavaScript functies (niet als DOM-objecten direct):
- Agent genereert een functie die de widget kan reconstrueren
- Functie wordt opgeslagen, niet de widget zelf
- Bij page reload: functie wordt opnieuw uitgevoerd → identieke widget
- Voordeel: persistentie zonder server-side state

### Module Systeem

Capabilities worden geleverd als `SKILL.md` plaintext bestanden die agents zelf kunnen schrijven en uitbreiden. Geen complex JSON tool-call structuur.

**HTML Extension seams**: `<x-extension id="path">` discovert automatisch matching files uit de module tree.  
**JS Hooks**: `space.extend(import.meta, async function name() {})` voor behavior seams.

---

## Browser Gebruik (Web Automation)

De browser-module gebruikt numbered reference boxes:

```
[button 18] Continue
[input text 30] Search
[link 12] Home
```

Commando's: `click`, `type`, `submit`, `evaluate`, `scroll`, navigation.

Voordeel ten opzichte van server-side browser automation: client-side executie vermijdt datacenter IP-blokkering door websites.

---

## Time Travel (Git-Based Undo)

Elke gebruikersdirectory is een standalone Git-repository. Alle changes worden automatisch getrackt.

- Maak twee uur terug ongedaan: één klik
- Revert individuele wijzigingen
- Admin mode als fallback als time travel zelf kapot is

Dit lost het fundamentele agent-breekt-zichzelf-probleem op zonder een tweede agent nodig te hebben.

---

## Admin Mode

Persistente "firmware"-laag die buiten de muteerbare customware staat:

- Altijd beschikbaar, ook als de agent de UI volledig kapot heeft gemaakt
- Split view: links admin interface (vast), rechts de kapotte Space Agent
- Toegang tot time travel, file browser, module management vanuit admin
- Ingang: `/enter` pagina die altijd statisch is

---

## Development Workflow (Van's Aanpak)

1. Creëer `AGENTS.md` hiërarchie en documentatieframework als eerste stap
2. Laat Codex itereren op system prompt: drie versies per iteratie (conservatief, medium, wild)
3. Geautomatiseerde test harnesses voor elke iteratie
4. Developer-rol: spot inefficiënties en fouten, geef geen taken meer handmatig uit

> *"I don't do anything else than try to spot inefficiencies and mistakes."*

Resultaat: 250+ system prompt iteraties automatisch gegenereerd en getest; developer schrijft nul regels code.

Codex vs Claude Code observatie: Codex beter voor autonome agentic taken met complexe refactors en langlopende debugging; Claude Code beter voor uitleg, interview-stijl ideeën ontwikkelen en project-opstart.

---

## CLI Referentie

```bash
node space serve              # Start server
node space supervise          # Zero-downtime auto-updates
node space get/set <param>    # Runtime parameters
node space update             # Update framework
node space user create admin --password "..." --full-name "..." --groups _admin
node space group create/add/remove
npm run dev                   # Development mode met auto-reload
```

**Key parameters** (commands/params.yaml):
- `CUSTOMWARE_PATH` — parent directory voor L1/L2 storage
- `CUSTOMWARE_WATCHDOG` — live backend watching (default: true)
- `USER_FOLDER_SIZE_LIMIT_BYTES` — per-user folder cap
- `LOGIN_ALLOWED`, `CLOUD_SHARE_ALLOWED` — feature gates
- `WORKERS` — HTTP worker count voor clustering

---

## Do Not Rules (vanuit AGENTS.md)

- Geen features toevoegen die de gebruiker niet expliciet gevraagd heeft
- Geen ad hoc scratch directories onder de repo
- Geen gegenereerde binaries of build artifacts tracken
- Geen feature IDs hardcoderen als metadata-driven discovery beschikbaar is
- Geen compatibility shims zonder expliciete gebruikersvraag
- Geen frontend werk naar backend verplaatsen uit gewoonte
- Geen one-off loader paths als bestaande handler systemen van toepassing zijn
- Geen CDN dependencies voor required framework assets

---

## Relevantie voor Jengo

| Space Agent patroon | Jengo toepassing |
|--------------------|-----------------|
| AGENTS.md hiërarchie per module | Jengo CLAUDE.md uitbreiden naar per-module docs |
| Time travel via git per user directory | Worktree cleanup/recovery mechanisme verbeteren |
| Admin mode recovery layer | Jengo needs een recovery-state die buiten de agent-loop staat |
| Transient context management | Jengo context window optimalisatie bij lange agent-runs |
| Token-efficient JS execution protocol | Relevant voor toekomstige Jengo web-interface |
| Frontend-first policy | Jengo dashboard: UI logica in browser, server alleen voor auth/security |

---

## Verbindingen

- `jengo-system-private` — AGENTS.md hiërarchie direct toepasbaar op Jengo module structuur
- `jengo-registry-machine` — worktrees.pool.md kan worden uitgebreid met git-based time travel per worktree
- `ai-consciousness-machine-welfare.md` — Van's observatie over developer-als-fout-spotter vs. coder raakt aan de vraag van human-AI co-adaptation

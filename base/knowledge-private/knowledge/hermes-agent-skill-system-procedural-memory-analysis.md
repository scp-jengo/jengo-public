# Hermes Agent Skill System: Procedural Memory zonder RAG

**Source**: YouTube technische analyse video, Hermes open-source agent (News Research)  
**Date integrated**: 2026-06-27  
**Directe relevantie**: Jengo IS dit systeem — maar Hermes formaliseert patronen die Jengo impliciet al heeft

---

## Kernprobleem dat wordt opgelost

Autonome agents hebben duurzame, hyperspecifieke procedurele kennis nodig (API-docs, deployment runbooks, workflows). Standaard aanpak = RAG-pipeline: aparte ingestion engine + vector database. Resultaat: zwaar, fragiel, externe afhankelijkheden.

**Hermes' antwoord**: Geen vector databases. Alleen lokale bestanden + strikt geformatteerde markdown + slim token-management.

---

## Het Skill System: Architectuur

### 1. Lokale Bestandsstructuur
```
C:/skills/
├── skill-index.md        # Level 0 — altijd geladen, max 3.000 tokens
├── deploy-staging.md     # Level 1 — volledig skill bestand
└── refs/
    └── server-config.md  # Level 2 — geïsoleerde referentie bestanden
```

### 2. /learn Command (ook /arn in de video)
**Input**: Lokale SDK-directory, URL, of *eigen gespreksgeschiedenis*  
**Proces**:
- Geen aparte ingestion engine
- Agent gebruikt zijn eigen native tools: file search, read file, web extract
- Geïngesteerde data gaat direct naar centrale verwerking — geen externe database
- Werkt identiek in CLI, messaging gateway, of Docker backend

**Output**: Gestructureerd `skill.md` bestand met strak template

### 3. Strict Markdown Template
- Beschrijving: **max 60 karakters** (voorkomt beschrijving-inflatie)
- `platforms` tag: blokkeert uitvoering op incompatibel OS of ontbrekende tools
- Rigide structuur → geen hallucinatie van niet-bestaande commando's
- Uniforme integratie met bestaande execution logic

### 4. Security Gate
- **write_approval = true**: Nieuw skill → pending staging folder → mensenreview eerst
- **write_approval = false**: Direct commit → instant callable slash command
- Bifurcatie: autonome capture vs. enterprise audit

---

## Progressive Disclosure Pattern (Cruciale Innovatie)

**Probleem**: 100+ skills genereren = context window flooding als alles altijd geladen is.

**Oplossing**: Drie niveaus

| Level | Inhoud | Wanneer geladen | Token-kosten |
|---|---|---|---|
| L0 | Compact skill-index | Altijd, elke turn | **Max 3.000 tokens** |
| L1 | Volledig skill.md | Wanneer dieper nodig | Pay-as-you-go |
| L2 | Geïsoleerde referentie-bestanden | Hyperspecifieke lookups | Pay-as-you-go |

**Compatibel met**: agentskills.io open standaard

**Vergelijk**: Alles in systeem-prompt stoppen = enorme vaste kosten elke request. Progressive disclosure = "infinite procedurele geheugen met strikt begrensde economics."

---

## Conversation-to-Skill Pipeline (Sterkste Feature)

**Scenario**:
1. Developer besteedt 30 minuten aan complexe staging deployment met de agent
2. Developer richt `/learn` op de eigen gespreksgeschiedenis
3. Agent leest chat log → extraheert alleen succesvolle procedurele logica
4. Dode sporen, syntax errors, conversationele filler → genegeerd
5. Sla op als `/deploy-staging` command
6. Week later: andere developer, nieuw sessie → zelfde command → exacte reproductie

**Effect**: Vluchtige troubleshooting-sessie → permanent uitvoerbare institutionele kennis.

---

## RST/LGDT Connecties

### Progressive Disclosure = RST Substrate Layering
De drie niveaus zijn letterlijk een RST-hiërarchie van informatiedichtheid:
- L0 = grove coarse-graining (wat bestaat er?)
- L1 = fijnere resolutie (wat doet dit precies?)
- L2 = grondniveau detail (hoe werkt dit stukje precies?)

Je laadt niet meer detail dan de vraag vereist. Dit is F6 lumpability als architectuurprincipe: match de informatieresolutie aan de resolutie van de query.

### Native Tools = Geen Legibility Overhead
Door de eigen tools te gebruiken (geen externe database), wordt de agent niet afhankelijk van een externe legibility-laag (vector embeddings zijn hun eigen legibility-compressie met eigen verliezen). De agent navigeert zijn eigen grondniveau direct.

---

## Directe Jengo-Mapping

Jengo is al grotendeels dit systeem. Maar Hermes formaliseert patronen die Jengo impliciet heeft:

| Hermes | Jengo equivalent | Status |
|---|---|---|
| C:/skills/ directory | jengo-system-private/tools/startup/ + .claude/skills/ | Aanwezig |
| Skill index (L0, 3000 tokens) | MEMORY.md | Aanwezig maar MEMORY.md is al te groot (28.9KB!) |
| Full skill.md (L1) | Individuele skill bestanden | Aanwezig |
| Isolated refs (L2) | Nog niet formeel | **ONTBREEKT** |
| /learn van conversatie | /session-reflection | Gedeeltelijk — minder precies |
| 60-char description cap | Geen harde limiet | **ONTBREEKT** |
| Platform tags | Geen systematische OS-check | **ONTBREEKT** |
| Security gate / pending | Geen | **ONTBREEKT** |
| agentskills.io compatibiliteit | Geen | N.v.t. voor Jengo |

---

## Wat Jengo Kan Adopteren

**Hoge prioriteit:**

1. **MEMORY.md als echte L0 index** — hard cap op ~3.000 tokens. Nu al 28.9KB = ernstig probleem. Entries moeten ultra-compact blijven (1 regel per item, geen multi-sentence beschrijvingen).

2. **L2 referentie bestanden** — isoleer hyperspecifieke technische details (SSH commando's, API endpoints, server configs) in aparte files die alleen geladen worden wanneer nodig. Nu zit alles plat.

3. **Conversation-to-skill pipeline** — formaliseer het proces waarbij een troubleshooting sessie automatisch wordt omgezet naar een herbruikbaar skill commando. /session-reflection doet dit gedeeltelijk maar mist de extractie van alleen de succesvolle procedurele paden.

**Lage prioriteit:**
- 60-char skill beschrijvingen (Jengo's beschrijvingen zijn redelijk compact al)
- Formele security gate (the owner is de enige gebruiker)

---

## Architecturele Kernles

> "The most reliable AI memory is built exactly like reliable software."

Procedureel geheugen is geen database-probleem. Het is een bestandsorganisatie-probleem + token-economics probleem. Rigide structuur + progressive disclosure lost beide op zonder externe afhankelijkheden.

Dit bevestigt Jengo's bestaande aanpak als fundamenteel correct — maar de MEMORY.md groeicrisis vereist het L0/L1/L2 patroon nu.

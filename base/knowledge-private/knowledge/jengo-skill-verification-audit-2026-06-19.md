# Jengo Skill Verificatie Audit — 2026-06-19

**Aanleiding:** Open Skills analyse toonde dat verificatie als eerste-klas skill-component ontbreekt in de meeste agent-systemen. Dit is de Jengo-specifieke audit.  
**Methode:** Directe lezing van SKILL.md bestanden + inferentie van gedrag op basis van skill-beschrijvingen

---

## Bevindingen per skill

### ✅ STERK — Complete Work Verification
**Bestand:** `C:\Users\<user>\.claude\skills\complete-work-verification\SKILL.md`

Heeft:
- 8-staps checklist met expliciete bewijs-vereisten per stap
- Stap 6: "Screenshot/Recording Proof" — expliciete bewijs-vereiste
- "Red Flags - Work NOT Complete" sectie
- "Success Criteria" met aanvink-vakjes
- "Critical Rule: Screenshot proves it works. No screenshot = not verified."

**Verdict:** Dit is de gouden standaard. Dit is wat Open Skills bedoelt met "verification as part of the contract."

### ✅ GOED — Deploy .NET IIS
**Bestand:** `C:\Users\<user>\.claude\skills\deploy-dotnet-iis\SKILL.md`

Heeft:
- "Success Criteria" sectie: Build completes without errors / Files transferred / IIS pool restarted / API returns HTTP 200
- "Verification" sectie: Checks API health endpoint, Reports HTTP status code

**Verdict:** Adequaat. Vier concrete, verifieerbare criteria. Kan uitgebreid met "bewijs dat de API specifieke endpoint-data retourneert" (niet alleen HTTP 200).

### ⚠️ MATIG — Project Management
**Bestand:** `C:\Users\<user>\.claude\skills\project-management\SKILL.md`

Heeft:
- "Success Criteria" sectie onderaan
- Maar: geen per-stap bewijs-vereiste
- Workflow beschrijft STAPPEN, niet BEWIJS dat elke stap slaagde

**Ontbreekt:** "Doe niet verder naar stap 3 als stap 2 niet dit bewijs heeft opgeleverd."

**Verdict:** Beschrijft procedure correct maar geen verificatiecontract.

### ⚠️ MATIG — Deployment Reasoning
**Bestand:** `C:\Users\<user>\.claude\skills\deployment-reasoning\SKILL.md`

Heeft:
- Heldere PURPOSE → CONTEXT → SECURITY → CONFIG structuur
- Maar: geen expliciete "done when" conditie gevonden

**Verdict:** Procedureel sterk, verificatie implicit.

### ❓ ONBEKEND — Operationele Jengo Skills
De volgende skills zijn beschikbaar in Claude Code maar ik vond geen SKILL.md bestanden:
- `allocate-worktree`
- `release-worktree`
- `session-reflection`
- `github-workflow`
- `implement-todo`
- `session-reflection`

Deze zijn waarschijnlijk inline gedefinieerd in het Claude Code skill registry systeem, niet als bestanden. Hun verificatiecontract is onbekend zonder de bronbestanden te lezen.

**Actie nodig:** Localiseer deze skill-definities.

---

## Patronen

### Wat werkt
1. `complete-work-verification` heeft een bewijs-vereiste per stap — niet alleen aan het einde
2. `deploy-dotnet-iis` heeft concrete, binaire criteria (HTTP 200 = pass)
3. Beide skills definiëren "done" expliciet, niet als gevoel

### Wat ontbreekt in de meeste skills

**Patroon A — Einde-verificatie maar geen tussenstap-verificatie:**  
Skills die beschrijven wat te doen per stap maar niet welk bewijs vereist is om naar de volgende stap te gaan. Je kunt step 1 gedeeltelijk uitvoeren en toch doorgaan.

**Patroon B — Impliciete "done" definitie:**  
"Project is fully mapped" is een claim, niet een verificeerbare toestand. "project-validate.ps1 shows 0 errors" is een verificeerbare toestand. Sommige skills beschrijven het eerste zonder het tweede.

**Patroon C — Geen "bewijs-artefact" specificatie:**  
`complete-work-verification` eist een screenshot. Zonder die specificatie zal een agent "done" claimen zonder bewijs. De meeste andere skills specificeren niet welk concreet artefact bewijst dat de skill succesvol uitvoerde.

---

## Aanbevelingen

### Prioriteit 1: Voeg verificatiecontract toe aan elke SKILL.md

Template (van Open Skills + Jengo `complete-work-verification`):

```markdown
## Verificatiecontract

**Niet klaar zonder dit bewijs:**
- [ ] [Bewijs-item 1: specifiek, binair, extern verifieerbaar]
- [ ] [Bewijs-item 2: concreet artefact of commando-output]

**Red flags — skill NIET klaar als:**
- [ ] [Specifieke faalconditie]

**Bewijs-artefact:**
[Screenshot / commando-output / log-entry / bestand op disk / API-response — specificeer wat]
```

### Prioriteit 2: Tussenstap-verificatie in lange procedures

Voor skills met 4+ stappen: voeg per stap een "ga pas verder als:" conditie toe.

### Prioriteit 3: Localiseer operationele Jengo skills

De onbekende skills (allocate-worktree, release-worktree, etc.) zijn het meest kritisch voor Jengo's core workflow. Als deze geen verificatiecontract hebben, is het juist die operaties waarbij fouten de grootste impact hebben.

### Prioriteit 4: Session-to-skill flywheel

`session-reflection` logt lessen maar maakt er geen skill-kandidaten van. Voeg een sectie toe: "Als de sessie een herhalend, niet-voor-de-hand-liggend patroon opleverde: maak een draft SKILL.md als kandidaat."

---

## Vergelijking met Open Skills standaard

| Component | Open Skills standaard | Jengo complete-work-verification | Jengo overige skills |
|-----------|----------------------|----------------------------------|----------------------|
| Trigger | Expliciet | ✅ Expliciet | Meestal ✅ |
| Boundary (wanneer NIET) | Expliciet | ✅ "Red Flags" sectie | ❌ Vaak afwezig |
| Job ownership | Specificeer | ✅ "Purpose" sectie | ✅ Aanwezig |
| Tools/files | Specificeer | ✅ Stap-voor-stap | ✅ Aanwezig |
| Output definitie | Specificeer | ✅ PR-template vereist | ⚠️ Impliciet |
| **Verificatiecontract** | **Expliciet bewijs** | **✅ Screenshot + checklist** | **❌ Meestal afwezig** |

---

## Conclusie

Jengo's beste skill (`complete-work-verification`) overtreft de Open Skills standaard. Jengo's gemiddelde skill ligt onder de Open Skills standaard op het punt van verificatie. De kloof is specifiek: procedure wordt goed beschreven, bewijs niet.

**Directe actie:** `project-management` SKILL.md uitbreiden met verificatiecontract als pilotcase. Als dat goed werkt, template toepassen op de andere skills.

# Workflow Topology Playbook (long-term)

**Rol:** het "long-term playbook" uit MANTA (`../knowledge/manta-topology-adaptation-multiagent.md`), toegepast op onze eigen Workflow-tool. **Raadplegen vóór het schrijven van elk Workflow-script. Les toevoegen na elke run met een structurele vondst.** De reflector-cadans is kaizen: lessen hieronder periodiek comprimeren naar standing principles.

---

## Standing principles

1. **Kleinste topologie eerst.** Kies de kleinste topologie waarin elke agent een onderscheidende, noodzakelijke bijdrage levert. Extra agents kosten tokens én introduceren gecorreleerde fouten, dubbel werk en premature consensus.
2. **Topologie-keuze vooraf > mutatie achteraf.** (MANTA-ablation: 71% → 57% zonder planning.) Besteed de denk-tijd aan de startvorm, niet aan reparatie onderweg.
3. **Bij falen: eerst herverdelen, dan pas toevoegen.** Slechts ~9% van succesvolle reparaties voegt een agent toe; meestal is de fix herordening, specialisatie, splitsing van een overbelaste agent, of het beperken van zichtbaarheid.
4. **Eén mutatie per repair-run.** Wijzig één structureel ding en hergebruik `resumeFromRunId` (ongewijzigde prefix komt uit cache). Meerdere mutaties tegelijk = niet meer attribueerbaar wat werkte.
5. **Organisatie vóór model-upgrade.** Faalt een multi-agent-run procedureel, controleer eerst de communicatietopologie en informatie-zichtbaarheid voordat je een duurder model inzet of "harder laat redeneren".
6. **Audit het proces, niet alleen de output.** En kalibratie daarbij: een proces-vlag betekent structureel risico, geen fout antwoord — correcte output met rommelig proces = les noteren, niet herdraaien.
7. **Stateless rollen boven gedeelde staat.** Agents zijn tijdelijke computationele rollen; alle taak-staat leeft in script-variabelen met schema-gedwongen structured outputs (onze evidence ledger). Geen agent "onthoudt" iets — het script onthoudt.

## Keuzetabel: taakvorm → topologie

| Taakvorm | Topologie | Workflow-primitief |
|---|---|---|
| Enkelvoudige redeneer-/reken-taak, geen natuurlijke decompositie | **Singleton + self-refine** | Geen workflow; één agent, evt. zelf-kritiekronde. MANTA-benchmark: dit verslaat multi-agent op pure reasoning (96.7 vs 91) |
| Onafhankelijke deelonderzoeken, conclusies samenvoegen | **Star** (fan-out + synthese) | `parallel()` + synthese in script of één synthese-agent |
| Vaste bewerkingsvolgorde per item (vind → transformeer → verifieer) | **Chain per item** | `pipeline()` — géén barrier tussen stages tenzij cross-item dedup nodig |
| Oplossingsruimte breed, kwaliteit boven snelheid | **Debate / judge panel** | N onafhankelijke pogingen vanuit verschillende invalshoeken + jury + synthese |
| Bevinding kan plausibel-maar-fout zijn | **Voting / adversarial verify** | 3-5 onafhankelijke refuters, meerderheidsbeslissing; lenzen diversifiëren als er meerdere faalwijzen zijn |
| Onbekende omvang (bugs, edge cases, sweep) | **Loop-until-dry** | Finder-rondes tot K rondes niets nieuws; dedup tegen `seen`, niet tegen `confirmed` |

**Attributen om te wegen bij de keuze** (uit MANTA's planner-prompt, direct bruikbaar): behoefte aan breedte/parallellisme · behoefte aan debat · behoefte aan verificatie · hallucinatierisico · risico op dubbel werk / redundante agents · risico op premature consensus · decompositie-kwaliteit.

## Mutatie-grammatica (voor repair-runs met resumeFromRunId)

Kies er precies één:
- **add verifier** — laag-vertrouwen output zonder onafhankelijke validatie
- **split agent → subgroep** — één agent kreeg een te brede prompt (overload: lange, onsamenhangende output, halve dekking)
- **set group pattern** — subgroep van patroon wisselen (bijv. parallel → debate)
- **add/remove edge** — agent had context nodig die hij niet kreeg / kreeg context die hem bevooroordeelde
- **set visibility policy** — welke informatie in welke agent-prompt gaat, en wanneer (bijv. verifiers blind houden voor elkaars oordeel)
- **add agent** — pas als herverdeling aantoonbaar niet volstaat (~9%-regel)

## Post-run processcan (trace audit)

Na elke substantiële workflow-run, 30 seconden:
- [ ] Deden twee agents overlappend werk? → volgende keer scherper decomponeren of edge verwijderen
- [ ] Convergeerde een panel te snel op het eerste antwoord (premature consensus)? → verifiers blind maken voor elkaar
- [ ] Was één agent overbelast (prompt te breed, output te lang)? → splitsen
- [ ] Bleef een agent-resultaat ongebruikt? → agent schrappen (kleinste-topologie)
- [ ] Vlag zonder fout resultaat? → alleen les noteren, niet herdraaien

Structurele vondst → één regel in **Lessons** hieronder (datum + taakvorm + vondst).

## Lessons from experience

*(append-only; kaizen comprimeert periodiek naar standing principles)*

- 2026-08-01 — seed: playbook aangemaakt bij MANTA-integratie; principes 1-7 komen uit het paper + HumanLayer-integratie, nog niet uit eigen runs. Eigen evidentie opbouwen vanaf hier.

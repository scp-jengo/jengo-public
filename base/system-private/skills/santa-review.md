# Santa Review · adversariële dubbel-review met context-isolatie

**Since:** 2026-09-06 (ECC-merge Tier 2, "santa-method") · Opt-in modus bovenop de bestaande
review-flow (task-review / auto-pr-review / reviewronde-sessies).

## Wanneer

- High-stakes PRs: security/auth-wijzigingen, deploy-scripts, betalings-/facturatielogica,
  migraties op prod-data, wijzigingen aan de hook-/enforcement-laag zelf.
- Elke PR waar de schrijver en reviewer dezelfde sessie-lineage delen (zelfde context =
  zelfde blinde vlekken; zelf-review mist ~32% van gedragsveranderende output, zie
  rules/verification-first.md V3).
- Op verzoek: "santa review" / `--santa`.

## Protocol

1. **Genereer** (bestaande flow): implementatie + PR zoals normaal.
2. **Dubbel-review, geïsoleerd:** spawn TWEE onafhankelijke review-subagents (Agent-tool),
   zelfde rubric, ZERO gedeelde context · geen van beiden ziet het oordeel, de bevindingen
   of zelfs het bestaan van de ander. Beiden krijgen: de diff, de taakbeschrijving, de
   rubric, en de opdracht om te REFUTEREN (zoek waarom dit fout is, niet waarom het goed is).
3. **Verdict-gate:** beide moeten PASS geven. Eén FAIL = fix-cyclus.
4. **Fix-cyclus:** verzamel ALLE flags van beide reviewers, fix alles in één ronde,
   dan opnieuw twee VERSE reviewers (niet dezelfde context hergebruiken). Herhaal tot
   convergentie; na 3 rondes zonder convergentie → escaleren naar the owner i.p.v. doordrukken.
5. **Rubric-basis** (uitbreidbaar per domein): correctness/edge-cases, security
   (injection/auth/secrets), regressierisico + testdekking, en verification-first V6
   machine-checks aanwezig.

## Kerninvariant

Context-isolatie is het hele punt. Reviewers in dezelfde sessie-context zijn één reviewer
met twee stemmen. Gebruik verse subagents per ronde; geef ze nooit elkaars output.

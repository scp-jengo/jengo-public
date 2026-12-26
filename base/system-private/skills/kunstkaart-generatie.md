# Skill: AI-kunstkaart generatie & uitlijning (zelfontwikkelend)

**Status:** actief · **Ontstaan:** aug 2026, a client project waterkaart
**Canonieke methodiek:** `waterkaart-repo → tools/genart/METHODIEK.md`
(die is leidend voor techniek; deze skill regelt activatie, werkwijze en
de zelfontwikkel-loop)

---

## Wanneer activeert deze skill

- Een nieuwe stijl/kunstkaart genereren uit OSM/kadaster-data (elk project)
- Meldingen als: "tile verschoven", "route loopt naast het water",
  "kaart is wazig", "gracht klopt niet", "ik zie de oude versie"
- Elke taak die GPT-image tiles combineert met echte geo-coördinaten

## Kernprincipes (samenvatting; detail in METHODIEK.md)

1. **Skelet is koning.** De kunst is zo goed als het skelet: alle
   waterlopen/wegen die erop moeten, moeten in de brondata zitten
   (OSM-extract → aanvullen via Overpass/PDOK-BGT waar nodig).
2. **Scherp blenden, nooit feather-middelen** over twee generaties
   (spookzones). Sequentieel alpha-over met TRIM+smalle rand.
3. **Meet nooit alleen op blokniveau** — uniforme gebieden (meren)
   domineren en maskeren deelblok-fouten. Subvensters + top-5 pieken.
4. **Aliasing-regel:** meting "perfect" + gebruikersoog "slechter" ⇒
   periodieke content, tweede fase-piek zoeken. De mens wijst de
   richting (pijlen-screenshot), machine kwantificeert daarbinnen.
5. **Kunst vs. route:** op een stijlkaart ligt de route op het
   gescHILDERDE water. Bij dichte linten: route naar de art traceren,
   niet eindeloos de art naar de data schuiven.
6. **Cache-checklist vóór tile-chirurgie:** deploy-hash, tile-byte-hash
   live, ?v=-parameter, 10-min config-bucket, open tabbladen,
   localStorage-overrides. Pas als die allemaal kloppen is het de kaart.
7. **Verifieer vóór deploy** op exact de gemelde uitsnede met
   waarheidslijnen (bekende geometrie over de tiles, native resolutie).
8. **Human-in-the-loop is een feature.** Eén screenshot met pijlen van
   de gebruiker is beslissender dan tien metingen. Vraag erom; maak het
   makkelijk (tile-URL, plaatsnaam, pijlen).

## Werkproces bij melding

`METHODIEK.md §8` — samengevat: screenshot → template-match lokaliseren
(z16/17/18) → reproduceren met waarheidslijnen → subvenster-metingen →
taxonomie §4 → getaperde ingreep → visuele verificatie → deploy met
hash-check → gebruiker laten bevestigen.

## Zelfontwikkel-loop (VERPLICHT na elk incident)

Na elke sessie waarin deze skill actief was:

1. **Les extraheren:** wat was nieuw? (nieuw defecttype, nieuwe
   meetvalkuil, nieuwe fix-techniek, nieuwe cache-laag)
2. **METHODIEK.md bijwerken** in de projectrepo:
   - nieuwe regel in §9 Lessenlogboek (datum + één alinea)
   - taxonomie §4 uitbreiden als het een nieuw defecttype is
   - meetvalkuilen §3 uitbreiden als een meting opnieuw loog
3. **Deze skill bijwerken** als het principe projectoverstijgend is
   (kernprincipes hierboven aanvullen/aanscherpen).
4. **Kaizen:** compacte les naar
   `jengo-knowledge-private/logs/kaizen_pending.md`.
5. **Commit + push** beide (projectrepo én system-private).

Criterium voor "les": iets dat een toekomstige sessie ≥30 minuten
zoeken bespaart, of een fout die twee keer gemaakt is.

## Herbruikbare bouwstenen (bewezen code, in E:\temp van sessie aug-2026;
bij hergebruik: promoveren naar tools/ van het betreffende project)

| Bouwsteen | Wat het doet |
|---|---|
| template-match screenshot→mozaïek | gebruikerslocatie exact vinden (multi-zoom fase) |
| top-5 piekenlijst (non-max supp.) | alias-kandidaten zichtbaar maken |
| geconstrainde piekzoektocht | piek in mens-aangewezen richting |
| getaperde chunk-warp (1D/2D smoothstep) | deelblok schuiven zonder buurschade |
| watermask rij/kolom-scan | één feature meten t.o.v. bekende lijn |
| geschilderd-water-tracer | route-waypoints uit de art halen |
| BGT-waterdeel fetch + centerline-trace | ontbrekende grachten uit kadaster |
| waarheidslijn-render | geometrie over tiles, decisieve visuele check |
| Playwright client-audit | localStorage/tile-URLs/verse-load in de browser v.d. gebruiker |

## Lessenlog (projectoverstijgend)

- **2026-08 (waterkaart):** volledige saga — zie METHODIEK.md §9. De
  drie duurste inzichten: (a) spookzones/ontbrekende content zijn
  content-defecten, geen offsets; (b) aliasing in periodieke bebouwing
  maakt fase-metingen onbetrouwbaar precies wanneer ze het zekerst
  lijken; (c) de helft van "de kaart is fout"-meldingen was client-state
  (tabbladen, localStorage, cache-buckets) — check dat éérst.

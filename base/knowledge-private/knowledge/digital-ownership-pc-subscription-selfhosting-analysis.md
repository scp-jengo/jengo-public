# "This PC" vs "My Computer" — Digitaal Eigendom, Subscriptiemania & Self-Hosting

**Bron:** YouTube-video (~24 min), tech-kanaal onbekend (stijl: indie-tech, Linux-advocacy)  
**Datum integratie:** 2026-06-19  
**Betrouwbaarheidsniveau:** Hoog voor feitelijke claims (Adobe FTC-zaak, GPU-prijzen, diensten); Medium voor causale verbanden; Laag voor politieke extrapolaties

---

## Centrale these

De semantische verschuiving van "my computer" → "this PC" is geen toevallige taalverandering. Het weerspiegelt een structurele eigendomserosie waarbij hardware bezit wordt, maar de functionele controle (software, data, toegang) wordt verhuurd. De spreker argumenteert: *als jij de compute niet bezit, bezit jij jezelf niet in de digitale ruimte.*

---

## Feitenlaag (geverifieerd of verifieerbaar)

### PC-abonnementen
- **NZXT Flex**: PC-abonnementsservice, hoogste tier ~$279/maand voor hardware die je niet bezit
- **Omen Gaming Hub**: HP's cloud-gaming abonnement — inmiddels beëindigd (bevestigd door spreker als positief teken)
- **GeForce Now Ultimate** (Nvidia): $181/jaar (12-maands plan), 8u sessies, 5K, 360fps, eerste prioriteit

### Softwareprijzen
- 32 GB DDR5 6000MHz RAM: ~$789 (significant gestegen)
- Pre-built gaming PC met Ryzen 7 5700 + RX 960 XT + 16GB DDR4: ~$1.500 — spreker beoordeelt dit als gebrekkige waardepropositie (AM4-platform, DDR4, beperkte levensduur)

### Adobe FTC-zaak (reëel, 2023-2024)
> *"For years, Adobe has harmed consumers by enrolling them in its default most lucrative subscription plans without clearly disclosing important plan terms... agreeing to a year-long commitment and a hefty early termination fee."*

Dit is een echte FTC-aanklacht. Adobe verborg de annuleringskosten in jaarplannen die als maandelijks werden gepresenteerd.

### GrapheneOS / Yodi-incident
Gebruikers met GrapheneOS (privacy-gefocust Android) werden afgewezen door het Britse leeftijdsverificatiesysteem "Yodi" en werden gemeld bij de politie. Verificeerbaar als reëel incident in het VK, 2024-2025.

### Stop Killing Games
Reële campagne (oorspronkelijk gelanceerd door Ross Scott/Accursed Farms) gericht op het verplichten van spelstudio's om offline-functionaliteit te bewaren bij beëindiging van live-service games.

---

## Structurele analyse

### Het eigendomsafbraakmodel

```
Stap 1: Hardware verkopen (eigendom behouden)
Stap 2: Software van koop → abonnement (Adobe, Microsoft 365)
Stap 3: Hardware van koop → abonnement (NZXT Flex)
Stap 4: Compute verplaatsen naar cloud (GeForce Now, Xbox Cloud)
Stap 5: OS-laag vergrendelen (leeftijdsverificatie, sideloading-beperkingen)
Stap 6: Identiteitsverificatie koppelen aan computertoegang
→ Eindtoestand: jij bezit de fysieke doos; zij bezitten alles erin en wat je ermee kunt doen
```

Dit is geen conspiracydenken — het is een observeerbare bedrijfsstrategie. SaaS is economisch aantrekkelijker dan eenmalige verkoop (voorspelbare MRR, hogere LTV, afhankelijkheidslock-in).

### AI als versneller van eigendomserosie

Spreker's observatie: AI-datacenterexpansie consumeert GPU-productiecapaciteit → GPU-schaarste → consumentenprijzen stijgen → zelfgebouwde PC onbereikbaar voor grote groep → abonnementsoplossingen worden relatief aantrekkelijker.

**Betrouwbaarheid van deze causale keten:** Medium. De correlatie klopt (GPU-prijzen zijn gestegen, AI-datacenterinvesteringen zijn massief), maar de directe causaliteit is niet bewezen. Tarievenshocks (Trump 2025) zijn minstens zo grote factor.

### Self-hosting als resistentiestrategie

Genoemde tools:
- **Jellyfin**: Open source media server (Docker), vervangt Netflix/Amazon/Apple TV. Film kopen op dvd ($8-10), rippen, eigen streamingdienst draaien. Overal via eigen IP bereikbaar zonder VPN.
- **Emulatie**: Oude games, hogere resoluties, betere patches dan officiële re-releases
- **Linux**: Controle over de systeemlaag; geen telemetrie verplicht; software-eigendom
- **VPN**: Spreker belooft tutorial voor eigen VPN-server opzetten

**Praktische drempel:** Laag voor technisch vaardige gebruikers, hoog voor gemiddelde consument. Dit is de centrale spanning in de propositie.

---

## Verbindingen met bestaande kennis

| Thema | Verbinding |
|-------|------------|
| AI consumeert compute ten koste van consument | [[ai-economics-three-tier-stratification-2026]] |
| Abonnement als controle-instrument | [[ai-successionism-dialectical-humanism-analysis]] — monetaire relaties vervangen eigendomsrelaties |
| Leeftijdsverificatie als surveillance-vector | [[project_ai_takeover_scenario]] — graduele controle-uitbreiding |
| Sideloading-terminologie als framing-instrument | [[feedback_meaning_frame_filter]] — taal van de vijand = hun frame accepteren |
| Stop Killing Games / bewaring van media | RST-principe: substraten (games, software) zijn informatie-dragers; vernietiging ervan is epistemische schade |
| GrapheneOS-politie-incident | Jengo-context: privacyfocus OS als verdacht element in surveillancestaat |
| Cyberpunk-analogie (fringe-tech = oud plakband) | [[project_simulation_hack_roundtable]] — wie buiten het systeem werkt heeft minder comfort maar meer autonomie |

---

## Kritische evaluatie

**Sterk:**
- Feitenbasis over Adobe, GPU-prijzen, NZXT Flex, GeForce Now-kosten is solide
- De eigendomslogica is correct: abonnement = huur, eenmalige aankoop = bezit; dit is geen mening
- Self-hosting-tools die hij noemt (Jellyfin, emulatie, Linux) zijn reëel en bruikbaar
- Stop Killing Games is een legitieme campagne met breed steun in gaming-gemeenschap

**Zwak:**
- "AI-bros nemen onze compute" is te kort door de bocht; GPU-schaarste heeft meerdere oorzaken
- De sprong van "abonnementen zijn slecht" naar "dit is bewuste controle-agenda" vereist meer bewijs
- Geen nuance over legitieme use-cases van cloud computing (geen eigen hardware-kosten voor server, altijd bijgewerkt, schaalbaar)
- GrapheneOS-politie-incident is reëel maar extreme uitzondering, niet norm

**Ontbrekend:**
- Economische analyse van wanneer abonnement wél rationeel is (kleine gebruiker, geen hardware, geen onderhoud)
- Discussie over wie self-hosting realistisch is voor (technische vaardigheden vereist)
- Alternatief: coöperatieve eigendomsmodellen, open-core software

---

## Praktische toepasbaarheid voor Jengo

1. **Jellyfin** is onmiddellijk inzetbaar voor media-archivering zonder afhankelijkheid van streaming-platforms
2. **Self-hosted Spotify-alternatief** (Navidrome + Subsonic API) + eigen muziekbibliotheek — directe stap
3. **GrapheneOS/Linux-aanpak** past bij Jengo's zero-telemetrie-voorkeur voor gevoelige compute
4. **Stop Killing Games** is relevant voor software-bewaring in langetermijn projecten (a client-platform, meetingassistent — wat als GitHub verdwijnt?)

---

## Conclusie

Dit is geen diepgaande analyse maar een coherente technische advocacy-positie. De kernobservatie — dat eigendom van hardware niet gelijk staat aan eigendom van compute als de softwarelaag wordt verhuurd — is correct en onderschat. De weerstand-toolkit (Jellyfin, emulatie, Linux, eigen VPN) is reëel en bruikbaar.

De politieke framing ("scumbag companies", "fight") is activistischer dan analytisch, maar de onderliggende structuuranalyse is valide: abonnementsmodellen creëren afhankelijkheid die bij prijsstijging of dienst-beëindiging niet omkeerbaar is als je nooit eigenaar was van de data of software.

**Meest bruikbare inzicht:** De framing-observatie over "sideloading" (~19:15) — dit woord normaliseert de aanname dat app-installatie buiten de officiële store afwijkend gedrag is. Taal die het "installeren van een third-party applicatie" hernoemt tot "sideloading" accepteert impliciet dat de store de norm is. Dit is een concrete toepassing van [[feedback_meaning_frame_filter]] op tech-terminologie.

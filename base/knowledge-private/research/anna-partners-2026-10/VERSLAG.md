# Anna (anna.partners) · onderzoeksverslag

Datum: 2026-10-07 · aanleiding: cold e-mail van een afzender ([email removed], 04-10) n.a.v. de "Autonomous Agent Systems"-proofpagina, uitnodiging "Founding Builder Program" met "$80K monthly grant pool".

## TL;DR

Anna is een **echt product maar een opgeblazen belofte**. Het platform bestaat 8 maanden, wordt gebouwd vanuit Shanghai door een anoniem team zonder rechtspersoon, heeft een community van ~95 forumleden, en van de "$80K/maand grant pool" is na de eerste meetmaand aantoonbaar ~$600 toegekend aan 2 pseudonieme builders. "de afzender" heeft nergens op internet een voetafdruk. Geen klassieke scam (geen fees, geen crypto, echte software en documentatie), maar het realistische verdienplafond is $50-200/maand bij een tegenpartij die juridisch niet aanspreekbaar is. **Advies: niet in investeren; hooguit één testende reactie sturen met harde vragen.**

## 1. Wat Anna is

- Chat-first "universele AI-agent" met desktop-apps (macOS/Windows/Linux), geen mobiele app-store-aanwezigheid. Stack: FastAPI/Postgres/Redis-gateway, LangChain-orkestratie, NATS-bus, multi-LLM (Anthropic/Gemini/OpenAI-compatibel, gebruiker kiest model).
- Gebruikers activeren **Executas** (tools/skills) met @mention en **Apps** met #mention; apps kunnen een gesandboxte iframe-UI op het dashboard openen.
- Developer-model lijkt sterk op MCP (stdio JSON-RPC, describe/invoke, sampling = LLM-toegang zonder eigen API-key, per-user KV/object-storage, agent-sessies) maar is een **eigen, incompatibel protocol** · geen MCP-bridge gedocumenteerd.
- Belangrijk: Anna host je tool **niet** server-side; het proces draait op de machine van de gebruiker. Anna host alleen de UI-bundles, registry, storage en LLM-calls.

## 2. Founding Builder Program · de cijfers

| Tier | MAU-drempel | Uitkering/maand |
|---|---|---|
| E | 200+ | $50 |
| D | 500+ | $100 |
| C | 1.000+ | $200 |
| B | 4.000+ | $1.000 |
| A | 10.000+ | $2.500 |
| S | 20.000+ | $5.000 |

- Uitbetaling geclaimd als cash (wire/PayPal/Stripe), geen crypto, geen deelnamekosten.
- **Realiteit na meetmaand 1 (sept): 2 builders gekwalificeerd, beiden Tier D = $100/mnd + $200 bonus. Totaal ~$600 van de "$80.000".** Geen enkel onafhankelijk bewijs van ontvangen betalingen.
- Tier S vereist 20.000 maandelijkse gebruikers bínnen de Anna-client, terwijl de hele zichtbare community ~95 accounts telt. Wiskundig onbereikbaar.
- Spelregels op 04-10 eenzijdig gewijzigd (portfolio-aggregatie); discretionaire verbeurdverklaring ("Anna's decision is final", onbetaalde grants vervallen).

## 3. Wie erachter zit

- Domein geregistreerd 06-02-2026. About-pagina: nul namen, nul rechtspersoon, geen adres, geen land, geen investeerders. Geen terms-pagina op de site.
- Enige publieke engineer: één GitHub-account met een Shanghai-gebaseerd bedrijf als werkgever, alle commits met Chinese commit-messages. Of Anna een project van dat bedrijf is of een zijproject is niet vast te stellen.
- Forum-admins zijn pseudoniem. **De afzender van de mail: geen LinkedIn, geen GitHub, geen forumaccount, nul zoekresultaten · mogelijk een outreach-persona.** De mail is massa-outreach op gescrapete sites (hij "vond" de proof-campagnepagina's op example.com).

## 4. Developer-voorwaarden

- Mild en dun: geen IP-overdracht, geen exclusiviteit, geen fees. Publiek publiceren vereist wel een betaald Anna-abonnement (Pro/Max).
- Risico zit in wat ONTBREEKT: geen rechtskeuze, geen geschillenregeling, geen uitgeschreven revenue-share-percentages (alleen "zie Earnings view"), verwijdering/beëindiging zonder voorafgaande kennisgeving, verdiensten verbeurd bij (door hen vastgestelde) "artificial usage".

## 5. Wat Jengo er technisch mee zou kunnen

Porteren is goedkoop: bestaand Python/Node-tool of MCP-server → gepubliceerde Anna-app kost realistisch **2-5 werkdagen** (zonder UI) tot 1-2 weken (met iframe-UI). Kandidaten uit eigen stal: AI-vindbaarheidscheck, meeting-samenvatter, SEO-tooling, Snaplist-achtige apps. MAAR: zonder gebruikers op het platform is MAU-gebaseerde beloning waardeloos; wij zouden hún marketplace bootstrappen voor maximaal $50-200/mnd.

Strategisch interessanter dan het geld:
1. **Categorie-validatie**: Anna is exact de categorie waar the ownerAI/"bouw je eigen agent" (zie ook Lua/heylua-notitie) in zit. Hun docs (sampling-API, Executa-lifecycle, app-store-review-flow) zijn gratis studiemateriaal voor ons eigen platformontwerp.
2. **Optiewaarde**: mocht Anna onverwacht tractie krijgen, dan is een port van één bestaande tool klein werk. Die optie blijft open zonder nu iets te doen.

## 6. Risico's bij meedoen

- Desktop-client + lokale tool-executor van een anonieme Chinese partij met brede machinetoegang installeren = supply-chain/datarisico. **Nooit op een werkmachine.**
- Geen rechtspersoon = geen verhaal bij niet-betalen.
- Reviewproces zonder SLA; afhankelijkheid van pseudonieme admins.

## 7. Advies

**Niet in investeren.** Twee redelijke opties:
- **A (aanbevolen): één korte testmail terug** met harde vragen (rechtspersoon + jurisdictie, bewijs van daadwerkelijke uitbetalingen, actieve gebruikersaantallen platform-breed, revenue-share-percentages zwart op wit). Kost 2 minuten; hun antwoord (of het uitblijven ervan) beslist. Pas bij bevredigend antwoord eventueel 2-3 dagen besteden aan een wegwerp-pilot in een geïsoleerde VM.
- **B: negeren.** Geen verlies; de optie om later in te stappen blijft bestaan.

Wat we NIET doen: iets Anna-exclusiefs bouwen, de client op een werkmachine installeren, of eigen klant-tooling aan hun registry hangen.

## Bronnen

- Developer-docs: anna.partners/developers (19 pagina's gelezen; lokale kopieën E:\temp\anna-docs\)
- Programma: forum.anna.partners topic 205 (admin-post, 03-08 + update 04-10) · Luma-evenement (48 aanmeldingen)
- RDAP domeinregistratie 06-02-2026 · github.com/Anna-Partners/anna-developer-docs (1 contributor) · forum-API (~95 users) · dorahacks.io hackathons ($300 resp. $6.000 pools) · 101aitools.com/tool/anna · alternativeto.net (1 review)

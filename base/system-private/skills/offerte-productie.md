---
name: offerte-productie
description: Activeer het Offerte Productie Systeem (OPS) voor het opstellen van professionele offertes. Interviewt de gebruiker, genereert 3 pakketten (simpel/standaard/maximaal), produceert zowel een Markdown als HTML versie, en slaat op in C:/projects/quotations.
category: business-documents
trigger_keywords: offerte, quotation, voorstel, tarieven, pakket, opdrachtbevestiging, diensten aanbod, prijsopgave
auto_activate: true
version: 1.1
created: 2026-04-11
updated: 2026-04-12
---

# Offerte Productie Systeem (OPS)

**Activeer OPS voor gestructureerde, professionele offerte-productie met 3 pakketten, HTML + Markdown output.**

## Wanneer te gebruiken

- Nieuwe offertes opstellen voor klanten
- Bestaande offerte sjablonen aanpassen
- Prijsstructuren uitwerken met meerdere opties
- Offertes in het Nederlands en/of Engels

**Auto-activatie bij keywords:**
- offerte, quotation, voorstel, tarieven, pakket
- opdrachtbevestiging, diensten aanbod, prijsopgave

---

## Werkwijze — 5 Fasen

### FASE 1: Interview klant

Stel maximaal 4 vragen per ronde via AskUserQuestion. Minimaal te achterhalen:

**Ronde 1 — Basisgegevens:**
1. Naam afzender / bedrijf
2. Naam klant + contactpersoon
3. Diensten of producten (wat wordt aangeboden)
4. Gewenste taal (NL / EN / beide)

**Ronde 2 — Commerciële details:**
1. Betalingsvoorwaarden (maandelijks vooraf / achteraf / aanbetaling)
2. Contractduur of looptijd
3. Startdatum of geldigheid
4. Specifieke pakketten of wensen (simpel/standaard/maximaal)

**Ronde 3 — Verificatie (indien nodig):**
- Controleer of prijzen incl. of excl. BTW zijn
- Vraag naar inclusief/exclusief posten
- Vraag naar garantie of opzegtermijn

---

### FASE 2: Pricing analyse

Na het interview:

1. **Map alle diensten** naar losse modules met eenheidsprijs
2. **Bouw 3 pakketten:**
   - **Simpel** — kernservice, laagste prijs, ideaal voor instap
   - **Standaard** — aanbevolen combinatie, meeste waarde
   - **Maximaal** — volledig pakket, premium prijs
3. **Bereken per pakket:**
   - Eenmalige kosten (setup, onboarding)
   - Maandelijkse kosten
   - Minimumperiode totaal
4. **Noteer** wat per pakket inbegrepen / niet inbegrepen is

---

### FASE 3: Offerte opstellen (Markdown)

Gebruik sjabloon `C:/projects/quotations/template-nl.md` (of `template-en.md`).

**Verplichte secties:**
- Afzendergegevens + klantgegevens
- Offertenummer (OFT-YYYY-NNN), datum, geldigheid
- Aanhef (kies passende variant)
- Omschrijving opdracht / context
- Tabel losse modules / diensten
- 3 pakketten met vergelijkingstabel
- Inclusief / exclusief overzicht
- Betalingsvoorwaarden
- Contractduur + opzegging
- Startdatum
- Geldigheid
- Algemene voorwaarden verwijzing
- Afsluiting + ondertekening
- Akkoordverklaring met pakketkeuze

**Naamgeving:** `offerte-[KLANTNAAM]-[YYYY-MM-DD].md`

---

### FASE 4: HTML versie genereren

**START ALTIJD MET HET TEMPLATE** — kopieer `C:/projects/quotations/_template/offerte-template.html` en pas aan.

Of gebruik de wizard:
```powershell
cd <jengo-root>\jengo-system-private\tools\offerte
.\new-offerte.ps1 -Klant "KlantNaam"
```
Dit maakt automatisch HTML + MD aan, vult datum/nummer/afzender in, en opent de HTML in de browser.

**HTML kenmerken (bewezen design v1.0):**
- Kleurenschema: donkerblauw (#1a1a2e, #0f3460) + accent rood (#e94560)
- Gradient header, parties grid, intro box met blauwe border
- 3-koloms pakketkaarten met "Aanbevolen" badge op featured pakket (bij 4 pakketten: 2×2 grid — zie hieronder)
- Vergelijkingstabel met ✓/✗ checkmarks
- Optionele secties als HTML comments: pijlers, mockups, landingpagina-grid, startkosten, uitbreidingen
- Handtekeningblok met package checkboxes + handtekeningvelden
- Footer fixed op elke pagina met offertenummer + KvK
- Print-ready: `@media print { @page { margin: 0; size: A4; } }`

**⚠️ 4 pakketten → gebruik 2×2 grid, NIET 4-kolom:**
Op A4 (900px) geeft `grid-template-columns: 1fr 1fr 1fr 1fr` slechts ~210px per kaart — onleesbaar.
Gebruik bij 4 pakketten: `grid-template-columns: 1fr 1fr; gap: 18px;`
Geeft ~420px per kaart, volledige font-sizes behouden.

**⚠️ KRITIEKE Chrome print bug:**
`<li>` elementen in afsluiting/closing renderen blauw in PDF.
Gebruik ALTIJD `<div>` ipv `<li>` voor bullet points in de closing sectie:
```html
<!-- CORRECT: -->
<div style="color:#2d3748;">&#x2022;&nbsp; Tekst hier</div>
<!-- FOUT: -->
<li style="color:#2d3748;">Tekst hier</li>
```

**Naamgeving:** `offerte-[KLANTNAAM]-[YYYY-MM-DD].html`

---

### FASE 5: PDF genereren & Opslaan

**PDF genereren** (na het invullen van de HTML):
```powershell
cd <jengo-root>\jengo-system-private\tools\offerte
.\generate-pdf.ps1 "C:\projects\quotations\offerte-[KLANT]-[DATUM].html"
```
Of direct via Chrome:
```powershell
& 'C:\Program Files\Google\Chrome\Application\chrome.exe' --headless=new --disable-gpu --no-sandbox --run-all-compositor-stages-before-draw --print-to-pdf-no-header --no-pdf-header-footer "--print-to-pdf=C:\projects\quotations\offerte-[KLANT]-[DATUM].pdf" "file:///C:/projects/quotations/offerte-[KLANT]-[DATUM].html"
```

**Opslaan & rapporteren:**
1. Sla beide bestanden op in `C:/projects/quotations/`
2. Update `C:/projects/quotations/README.md` met nieuw bestand
3. Rapporteer aan gebruiker:
   - Welke pakketten zijn gemaakt
   - Prijsoverzicht per pakket
   - Welke placeholders nog ingevuld moeten worden (profiel the owner-dejong.json!)
4. Vraag of er nog verbeteringen gewenst zijn

---

## Pakketten — Ontwerpprincipes

| | Simpel | Standaard | Maximaal |
|--|--------|-----------|---------|
| **Doel** | Drempel verlagen | Sweet spot | Upsell |
| **Prijs** | Laagste | Midden | Premium |
| **Modules** | Kern + 1 extra | Kern + 3 extra | Alles |
| **Markering** | Neutraal | ⭐ Aanbevolen | Premium |

### Prijslogica
- **Simpel:** alleen de absolute kernservice
- **Standaard:** kern + de 2-3 meest waardevolle toevoegingen
- **Maximaal:** alles wat beschikbaar is
- Verhouding Simpel:Standaard:Maximaal idealiter ~1:3:4 of ~1:4:6

---

## Offertenummering

Format: `OFT-YYYY-NNN`

Ophalen volgend nummer:
```
ls C:/projects/quotations/offerte-*.md | count → NNN = count + 1
```

---

## Sjabloonlocaties & Tools

| Bestand | Gebruik |
|---------|---------|
| `C:/projects/quotations/_template/offerte-template.html` | ⭐ **HOOFD HTML TEMPLATE** — generiek, alle secties, [[PLACEHOLDERS]] |
| `C:/projects/quotations/template-nl.md` | NL Markdown sjabloon |
| `C:/projects/quotations/template-en.md` | EN Markdown sjabloon |
| `C:/projects/quotations/_profile/the owner-dejong.json` | Afzenderprofiel (KvK, BTW, IBAN etc.) |
| `C:/projects/quotations/offerte-[KLANT]-[DATUM].html` | Referentie: eerste klantofferte (bewezen design) |

## Tools

| Script | Gebruik |
|--------|---------|
| `<jengo-root>/jengo-system-private/tools/offerte/new-offerte.ps1` | Wizard: maakt nieuwe offerte aan van template |
| `<jengo-root>/jengo-system-private/tools/offerte/generate-pdf.ps1` | PDF genereren vanuit HTML |

**Gebruik:**
```powershell
# Nieuwe offerte aanmaken:
cd <jengo-root>\jengo-system-private\tools\offerte
.\new-offerte.ps1 -Klant "BedrijfNaam"

# PDF genereren:
.\generate-pdf.ps1 "C:\projects\quotations\offerte-BedrijfNaam-2026-04-12.html"
```

---

## Output Checklist

Na afronding:

- [ ] `offerte-[KLANT]-[DATUM].md` aangemaakt in `C:/projects/quotations/`
- [ ] `offerte-[KLANT]-[DATUM].html` aangemaakt
- [ ] README.md bijgewerkt
- [ ] Alle placeholders geïdentificeerd en gerapporteerd
- [ ] 3 pakketten aanwezig met vergelijkingstabel
- [ ] Akkoordverklaring met pakketkeuze opgenomen
- [ ] BTW-behandeling duidelijk (incl./excl.)
- [ ] Contractduur en opzegtermijn vermeld
- [ ] Geldigheid offerte vermeld

---

## Activatie

**Expliciet:**
```
"Maak een offerte voor [klant]"
"Offerte productie systeem"
"OPS activeren"
```

**Auto-detect bij keywords:**
offerte, quotation, voorstel, tarieven, pakket, opdrachtbevestiging

**Respons:**
```
✓ OPS geactiveerd — Offerte Productie Systeem
Fase 1: Interview starten...
```

---

## Referentie Offerte: webshop (voorbeeld)

**Klant:** een kleine webshop (meubels)  
**Dienst:** AI-gedreven content marketing voor SEO + AIO optimalisatie  
**Eenmalige startkosten (ongeacht pakket):**
- Starter 15 blogs: €100
- Starter 8 landingpagina's (1 per productcategorie): €200
- Homepage & header redesign (mobiel + desktop): €100
- **Totaal eenmalig: €400**

**Landingpagina's:** 8 productcategorieën (1 per categorie)

**Pakketten:**

| Pakket | Maandprijs | Maand 1 incl. start | Inhoud |
|--------|-----------|---------------------|--------|
| Simpel | € 100/mnd | € 500 | 3 blogs/week |
| Standaard ⭐ | € 450/mnd | € 850 | + 4 landingpagina's/mnd + Facebook + Instagram |
| Maximaal | € 600/mnd | € 1.000 | + TikTok + SEO backlink blogs |

**Visuele placeholders in offerte:**
- Desktop mockup homepage (placeholder afbeelding)
- Mobiel mockup homepage (placeholder afbeelding)
- Per landingpagina: 1 productafbeelding placeholder

**Aanvullende modules (optioneel):**
| Module | Tarief |
|--------|--------|
| E-mail nieuwsbrief (maandelijks) | € 50/mnd |
| E-mail nieuwsbrief (wekelijks, klant levert korte tekst) | € 100/mnd |
| Google Business Profile (per optimalisatieronde) | € 50/ronde |
| Review template (eenmalig) | € 50 |

**Betalingsvoorwaarden:** Maandelijks vooraf, 14 dagen betalingstermijn  
**Contractduur:** Minimaal 3 maanden, daarna 1 maand opzegtermijn  
**Context:** Fictief voorbeeld; bedragen zijn illustratief. Informele toon gepast bij een bestaande relatie.

---

**Gebruik dit systeem ALTIJD bij het maken van offertes voor professionele output.**

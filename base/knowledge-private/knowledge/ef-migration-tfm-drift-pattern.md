---
title: EF Core migration onder TFM-drift en snapshot-drift
source: seo-god task 869d7xu14 (Step 3 pSEO velocity) — 2026-05-10
type: tool
date_integrated: 2026-05-10
tags: [ef-core, dotnet, migrations, snapshot, multi-repo, hazina-seogod]
relevance_to_jengo: Operationeel patroon dat in elke seo-god velocity-task hetzelfde gaat opduiken zolang Hazina op net10.0 staat en seo-god op net9.0; de orchestrator doet dit soort taken in serie en heeft dit fix-patroon nodig om door te kunnen werken zonder lokale builds op te geven.
---

# EF Core migration genereren onder TFM-drift en snapshot-drift

## Context

In `seo-god` is op `develop`:
- Hazina (sibling repo, sub-modules `Hazina.Auth.Core`, `Hazina.AI.Core`, etc.) gemigreerd naar `net10.0`
- `seo-god` zelf staat nog op `net9.0`
- Lokale machine heeft alleen .NET 10 SDK

Resultaat: `dotnet build` faalt met `NU1201: project Hazina.X is not compatible with net9.0` op `develop` zelf. Elke sister-PR (`#482`–`#489`) heeft dezelfde rode CI. Niet door iemands diff veroorzaakt — base-branch debt.

Daarbovenop: `develop`'s `SEOGodDbContextModelSnapshot.cs` is uit-sync met de live entity-config (vorige migrations werden gemerged zonder dat de snapshot mee werd geregenereerd). Dingen als `BlogPost.TargetPostType.HasMaxLength(50).HasDefaultValue("post")`, `WebsiteContentSettings`, `KnowledgeBaseCategories` ontbreken in de snapshot.

## Het probleem dat hieruit volgt

Wanneer een nieuwe migration wordt toegevoegd via `dotnet ef migrations add`:

1. EF tool wil het project bouwen → faalt door TFM-mismatch.
2. Als je dat oplost, vergelijkt EF de live model met de bestaande snapshot. Snapshot-drift wordt dan als "onverwerkte changes" geïnterpreteerd → de gegenereerde migration `Up`/`Down` bevat NIET ALLEEN jouw nieuwe tabellen, maar ook al die drift-fixes (die in werkelijkheid al in de DB zitten via vorige migrations).
3. Als die migration tegen een bestaande database draait → `column already exists` error op de drift-stukken.

## De fix (in deze volgorde)

### Stap 1 — TFM tijdelijk bumpen, niet committen

```powershell
# In worktree, alle .csproj's die naar Hazina verwijzen:
foreach ($p in 'SEOGod.Core','SEOGod.Infrastructure','SEOGod.API','SEOGod.Services','SEOGod.Tests') {
    (Get-Content "$p/$p.csproj") -replace 'net9.0','net10.0' | Set-Content "$p/$p.csproj"
}
```

### Stap 2 — Migration genereren

```powershell
dotnet ef migrations add <Name> `
    --project SEOGod.Infrastructure `
    --startup-project SEOGod.API `
    --context SEOGod.Infrastructure.Data.SEOGodDbContext
```

Dit produceert:
- `Migrations/<timestamp>_<Name>.cs` — bevat ALLE drift + jouw nieuwe schema
- `Migrations/<timestamp>_<Name>.Designer.cs` — target model
- `Migrations/SEOGodDbContextModelSnapshot.cs` — geüpdatete snapshot (ook drift-fixes)

### Stap 3 — TFM's terugzetten via `git checkout`

```powershell
git checkout HEAD -- backend/SEOGod.*/<*.csproj>
```

Niet via een tweede `sed` — die corrumpeert line-endings (LF↔CRLF). `git checkout` haalt de exacte bytes terug.

### Stap 4 — Migration trimmen

Hand-edit de `<timestamp>_<Name>.cs` zodat `Up()` en `Down()` ALLEEN de operations bevatten die bij jouw scope horen. Verwijder alle `AddColumn`, `AlterColumn`, `CreateTable`, `CreateIndex` die bij andere entities horen die elders al via een eerdere (incomplete) migration zijn gemerged.

### Stap 5 — Snapshot laten staan

De snapshot blijft zoals EF heeft geregenereerd. Hij representeert de cumulatieve model-state inclusief jouw nieuwe entities. Dat hij ook drift-fixes bevat is feature, geen bug — die drift was er al, alleen niet in het snapshot-bestand zichtbaar.

## Wanneer dit patroon valt

- Andere developers/agents kunnen lokaal niet bouwen tot Hazina/seo-god TFM-mismatch is opgelost.
- Je trimt de migration niet → migration faalt op productie-DB met `column already exists`.
- Je commit de TFM-bump → heel veel projects breken voor anderen.
- Je doet de TFM-bump met `sed -i` zonder daarna `git checkout` om line-endings te restoren → diff toont noise waardoor reviewers het echte werk niet vinden.

## Connected

- `feedback_pdf_generation_windows.md` (zelfde categorie: Windows-specifieke build-workarounds)
- Toekomstige seo-god velocity-tasks (Step 4, 5, 6, etc.) zullen dit patroon herbeleven. Als hierna nog steeds geen-één persoon de seo-god TFM heeft gebumpt, overweeg een aparte ClickUp-task voor "bump seo-god to net10.0" en koppel het als blocker aan alle openstaande velocity-PRs.

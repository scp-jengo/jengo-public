---
title: seo-god's develop branch has a pre-existing EF migration drift (TranslatedCategory) — don't attribute it to your own PR
source: task 943 (SEO God, regression-tracker auto-create option)
type: pattern
date_integrated: 2026-09-01
tags: [seo-god, ef-core, migrations, develop-drift, false-attribution]
relevance_to_jengo: prevents a future session from either (a) wrongly diagnosing its own unrelated PR as broken because `dotnet ef migrations has-pending-model-changes` returns true, or (b) "fixing" drift that isn't theirs to fix and colliding with whoever actually owns FAQTranslation.TranslatedCategory
---

# seo-god's develop has a real, pre-existing EF migration drift

## Core Claims
1. As of 2026-09-01, `dotnet ef migrations has-pending-model-changes --context SEOGodDbContext` on a clean `origin/develop` checkout of `owner/seo-god` returns **true** — `FAQTranslation.TranslatedCategory` exists on the C# model (added by commit `a7165870`, PR #781, "fix(faq): translate FAQ category labels per language") but was never captured in an EF migration.
2. Generating a throwaway migration to see what's actually missing (`dotnet ef migrations add TempCheckDrift --project SEOGod.Infrastructure --startup-project SEOGod.API --context SEOGodDbContext -o Migrations/TempDriftCheck`, then `dotnet ef migrations remove` to discard it) shows the drift is exactly one `AddColumn<string>("TranslatedCategory", "FAQTranslations", nullable: true)` — nothing else. This is additive/nullable, so it is not itself causing runtime bugs; SQLite/EF just silently created the column via `EnsureCreated`/whatever bootstrap path the app actually uses, without a tracked migration file for it.
3. This was discovered purely as a side effect of task 943's own merge (PR #757 was 39 commits behind develop, needed `git merge origin/develop`) — task 943 made zero changes to `FAQTranslation` or anything FAQ-related. Confirmed via `git log origin/develop --oneline --grep "TranslatedCategory"` that the drift traces to PR #781, unrelated to this task.
4. **Removing the throwaway migration also silently rewrites `SEOGodDbContextModelSnapshot.cs`** with cosmetic-only diffs (`b.ToTable("X")` → `b.ToTable("X", (string)null)`), an EF-tool-version formatting difference, not a real content change. `git checkout -- .../SEOGodDbContextModelSnapshot.cs` after removing a throwaway migration cleanly reverts this — always do that before committing/pushing, or you'll introduce pure noise into the diff.

## Key Concepts
- **Drift ≠ your bug.** `has-pending-model-changes` returning true is a repo-wide fact, not evidence your own change is incomplete. Before spending time "fixing" it (or worse, assuming your new migration is wrong because the tool still reports drift afterward), check whether the drift exists on a clean `origin/<base>` with none of your commits — if yes, it's pre-existing and out of scope.
- **Throwaway-migration diagnosis pattern**: `dotnet ef migrations add <Temp> ... -o Migrations/<TempDir>` then immediately `dotnet ef migrations remove` is a safe, reversible way to see *exactly* what EF thinks is missing, without committing anything. Always `git checkout --` the model snapshot file afterward since `remove` regenerates it with tool-version-specific formatting noise even when there's no real content change.
- **Two-project EF invocation**: `SEOGodDbContext`'s migrations live in `SEOGod.Infrastructure`, not `SEOGod.API` — `dotnet ef migrations add/remove` needs `--project SEOGod.Infrastructure --startup-project SEOGod.API --context SEOGodDbContext` (there's also more than one DbContext in this solution, so `--context` is mandatory or the command errors out asking you to disambiguate).

## Implications for Jengo
- Any SEO God task that runs `dotnet ef migrations has-pending-model-changes` as part of its own verification should NOT treat a `true` result as proof its own change is broken without first confirming the drift doesn't already exist on unmodified `origin/develop`.
- Whoever eventually owns FAQ/localization work on this repo should file a real migration for `FAQTranslation.TranslatedCategory` — not attempted here, out of scope for task 943's regression-tracker feature.
- When merging `develop` into a long-lived feature branch and then discarding a diagnostic migration, always `git checkout --` the model snapshot file before pushing — don't let EF-tool-version cosmetic noise ride along in your diff.

## Cross-reference
- Task 943/960 PR: https://github.com/owner/seo-god/pull/757
- Introducing commit: `a7165870` ("fix(faq): translate FAQ category labels per language (#781)")

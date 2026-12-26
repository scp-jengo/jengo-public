---
title: dotnet ef migrations add as a diagnostic leaves the ModelSnapshot dirty even after deleting the migration files; SEO God's develop has a real pre-existing drift source
source: task 554 (JengoWork board 5, SEO God), 2026-08-31
type: pattern
date_integrated: 2026-08-31
tags: [ef-core, migrations, sqlite, dotnet, seo-god, code-review, merge-conflict]
relevance_to_jengo: recurring diagnostic step ("is this EF drift my PR's fault or pre-existing?") has its own footgun distinct from the already-documented migrations-add-bundles-drift pattern
---

# dotnet ef migrations add as a diagnostic leaves the ModelSnapshot dirty; SEO God develop drift source identified

## Core Claims

1. `dotnet ef migrations add <ScratchName>` is a common, reasonable diagnostic move when
   `dotnet ef migrations has-pending-model-changes` reports drift and you need to see WHAT
   changed (it prints a real, readable `Up()`/`Down()` you can eyeball, unlike the terse
   has-pending-model-changes verdict). But the command mutates TWO things, not one:
   the new migration's own `.cs`/`.Designer.cs` files, AND the shared
   `*DbContextModelSnapshot.cs` (updated in place to the new "last known model" state).
2. Deleting the generated migration output folder afterward (`rm -rf Migrations/ScratchOutput`)
   removes only the first half. The snapshot file is a normal tracked file that was edited via a
   direct `Edit`-equivalent, not a byproduct of the folder — deleting the folder does nothing to
   revert it. `git status` after cleanup still shows the snapshot as modified, and if you don't
   specifically check for that, it can ride along uncommitted into whatever you commit next,
   introducing a real migration-less schema property into the snapshot that doesn't correspond
   to any actual migration in the repo (the exact kind of drift the sibling doc below warns
   about causing for someone ELSE's future diagnostic run).
3. Fix is mechanical once you know to look: `git checkout -- <path to ModelSnapshot.cs>` right
   after deleting the scratch migration folder, then `git status --short` to confirm clean,
   BEFORE touching anything else or pushing.

## Key Relations

- Sibling/distinct from `[[ef-migration-add-picks-up-unrelated-uncommitted-model-drift]]`: that
  doc is about a REAL, intentional migration silently bundling someone else's unrelated drift
  into itself. This one is about a THROWAWAY diagnostic migration leaving a side effect behind
  even though you never intended to keep the migration at all. Both are instances of "the tool's
  scope is bigger than the one thing you asked it to do" but the failure shape and the fix differ
  (strip-and-keep vs. delete-and-revert).

## SEO God — a real, currently-live drift source (2026-08-31)

While investigating `has-pending-model-changes` reporting drift on `fix/554-directory-citation-search-egress`
after merging `origin/develop` (76 commits behind), confirmed via a disposable
`git worktree add <path> origin/develop --detach` (never trust an ambient base-repo clone —
`C:/projects/seo-god`'s local `develop` was itself 16 commits stale) that the drift is **already
present on `origin/develop` itself**, not introduced by the merge:

- Commit `a7165870` ("fix(faq): translate FAQ category labels per language (#781)", merged
  2026-08-31 09:01, `owner/seo-god`) added `FAQTranslation.TranslatedCategory` to the C#
  model with the commit message asserting *"column already present in prod"* — i.e. the column
  was added directly to the production/dev SQLite file out-of-band (manual `ALTER TABLE` or a
  since-reverted migration), and the author added the matching C# property without ever
  generating/committing the EF migration for it.
- Net effect: `dotnet ef migrations has-pending-model-changes --context SEOGodDbContext` reports
  drift for EVERY branch that merges current `develop`, whether or not that branch touches
  anything FAQ-related. A scoped `dotnet ef migrations add` scratch-run to inspect it generates
  exactly one `AddColumn<string>("TranslatedCategory", "FAQTranslations", ...)` — confirming the
  property, not a migration, is the only thing missing.
- This is real base-branch debt (matches the "is the failure caused by THIS PR's diff, or
  inherited base-branch debt that affects sister PRs equally?" triage question every review/
  TODO session is already supposed to ask) — do NOT add a real migration for it inside an
  unrelated PR; that's someone else's fix to make deliberately (they may already know the prod
  column shape and want to control the migration's exact DDL). Just don't mistake it for your
  own PR's fault, and don't let a diagnostic `migrations add` for THIS drift leak into your own
  commit per the snapshot-cleanup gotcha above.

## Implications for Jengo

1. After ANY scratch `dotnet ef migrations add` used purely to eyeball drift (not to keep),
   immediately: delete the generated folder, THEN `git checkout -- <ModelSnapshot path>`, THEN
   `git status --short` to confirm zero uncommitted files before proceeding. Treat this as one
   atomic cleanup sequence, not two optional steps.
2. When `has-pending-model-changes` fires on a branch that just merged develop/main, don't
   assume it's the merge's fault — check it against a FRESH, disposable `git worktree add
   <path> origin/<base> --detach` (with a real `dotnet restore` — a stale ambient checkout of
   the base repo gives a false-clean result) before concluding your own diff caused it.
3. On `owner/seo-god` specifically: `FAQTranslation.TranslatedCategory` drift is known
   and pre-existing as of 2026-08-31 — don't re-diagnose it as a new bug on a future task; either
   ignore it (same as any other inherited base debt) or, if a task is specifically about EF
   migration hygiene, that's the file/property to fix.

## Connections to Existing Knowledge

- [[ef-migration-add-picks-up-unrelated-uncommitted-model-drift]] — sibling failure mode, same
  root tool, different trigger and fix shape.
- [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] / [[concurrent-session-independently-fixes-same-review-round-push-rejected-653]]
  — the same session also hit a live instance of the push-rejected concurrent-dispatch pattern
  on this exact task/PR (#789) while doing this EF investigation: a sibling session merged
  `origin/develop` into the same branch, pushed, and merged the PR into develop, all while this
  session was independently verifying the identical merge — recovered via `git fetch` +
  `git reset --hard origin/<branch>` + full rebuild/retest, no new content needed. Not written up
  as its own doc since the existing two already cover the mechanic; noted here only as
  confirmation it recurs and the documented recovery sequence worked cleanly a further time.

## Actionable Takeaways

- Add the snapshot-revert step to the mental checklist any time `dotnet ef migrations add` is
  used as a read-only diagnostic rather than a real migration.
- Don't burn time re-investigating `TranslatedCategory`/`FAQTranslations` drift on seo-god — it's
  known, dated, and traced to a specific commit.

---
title: SEO God AuditCategory enum + OverallScore array is a recurring merge-conflict hotspot
source: task 3356 (branch reconciliation), review of PR #883 vs already-merged PR #884
type: pattern
date_integrated: 2026-09-17
tags: [seo-god, merge-conflict, ef-core, enum, technical-audit, review]
relevance_to_jengo: SEO God's Technical Audit feature grows by adding new checker classes concurrently across independent tasks — this is the SECOND confirmed collision on the exact same two files, worth flagging as a known hotspot rather than re-deriving the fix from scratch each time.
---

# SEO God AuditCategory enum + OverallScore array — recurring merge-conflict hotspot

## Core Claims

1. Every new Technical Audit checker (`backend/SEOGod.Services/Audit/Checkers/*.cs`) adds one
   new `AuditCategory` enum member and one new `AuditRun.*Score` property, both wired into
   `TechnicalAuditService.ExecuteAuditAsync`'s `OverallScore` array literal.
2. Two checker tasks refined/implemented concurrently (independent branches, both based on an
   older `develop`) will very likely pick the SAME next-available enum ordinal for their new
   category — nothing in the codebase enforces uniqueness until the merge.
3. `AuditCategory` has no `[HasConversion<string>]`/explicit EF configuration → EF Core stores
   it as a plain `int` by default. **The ordinal value itself is live data**, not just a
   compile-time label — if the branch that merged FIRST is already deployed, any audit that has
   already run against it has real `AuditIssue.Category` rows using that ordinal.

## Key Relations

- `AuditCategory` enum member → `AuditRun.<Name>Score` property → `TechnicalAuditService`'s
  `ScoreFor(issuesByCategory, AuditCategory.X)` call → `OverallScore` array entry. All four are
  touched by every new checker, and only the LAST (the array literal) is where the two sides'
  additions land on the exact same line, so it always conflicts even though the other three
  auto-merge fine.
- If both sides picked the same ordinal, git sees a genuine content conflict on the enum
  declaration itself (not just the array) — this is the load-bearing conflict to resolve
  correctly, not a formality.

## Architecture / Mechanism

Confirmed instance: task 3356 (branch reconciliation) reviewed PR #883 (task 746, Meta Tag
Conflict Detector) — its branch had gone stale the moment PR #884 (task 3373, Social Share
Image Checker) merged to develop first. Both assigned `= 11` to their new enum member
(`MetaTags` vs `SocialShareImages`). Resolution:

1. **Keep the ALREADY-MERGED side's ordinal unchanged**, renumber the newcomer to the next free
   value. Never renumber the side that's already live — if any audit has run against develop
   since the first PR merged, its `AuditIssue.Category` rows already use that ordinal.
2. Combine both sides' addition to the `OverallScore` array (a plain list union, not an
   either/or choice — dropping either one silently excludes that category from the
   site-wide health score).
3. The two new EF migrations are safe to keep in original creation-date order even when that
   date sorts BEFORE the already-applied migration's date — EF Core's migrator tracks
   applied-vs-pending per migration ID independently; it does not require strict chronological
   application order, only that each `Up()` doesn't depend on a column a later-numbered
   migration adds. Both migrations here are single independent `AddColumn` calls, so this is
   safe by construction.
4. Frontend `TechnicalAuditPage.tsx` needs both sides' new lucide-react icon import — same
   "auto-merges everywhere except the one shared array/import line" shape.

## Implications for Jengo

Next time ANY task touches `backend/SEOGod.Services/Audit/Checkers/` (new checker) or
`AuditCategory.cs`/`AuditRun.cs`/`TechnicalAuditService.cs` directly:

- Before opening a PR, `git fetch origin develop` and check whether a sibling checker task
  merged in the meantime — if so, expect this exact 3-file collision and resolve it with the
  procedure above rather than treating it as a novel merge conflict.
- When reviewing a Technical Audit PR that's gone stale behind develop, grep
  `AuditCategory.cs` for the enum's current max ordinal BEFORE assuming the PR's own number is
  still free.

## Connections to Existing Knowledge

- General case: `stowaway-semantic-duplicate` pattern (two sibling PRs defining the same
  resource in non-overlapping locations, git sees no conflict) — this is the INVERSE shape:
  here git DOES flag the conflict (same enum ordinal, same line), the risk is picking the wrong
  side to renumber, not missing the conflict entirely.
- `jengo-knowledge-private/knowledge/seo-god-audit-checker-architecture-3374.md` — background
  on the `IAuditChecker`/checker-registration architecture this hotspot lives in.

## Actionable Takeaways

- Treat `AuditCategory.cs` as a shared-resource file requiring a live-develop check before any
  Technical Audit checker PR is finalized, not just before merge.
- When resolving: newcomer renumbers, incumbent's ordinal never changes, once merged/deployed.

## Update 2026-09-17 (task 3374, same session day as 3356/3373/746) — THIRD confirmed
## collision at the exact same ordinal (11), plus a new sub-finding: `WordPressService.cs`'s
## method-body conflicts can interleave across method boundaries

Task 3374 (LocaleConsistencyChecker/DescriptionDriftChecker, new `MetadataConsistency`
category) picked `= 11` for its new enum member too — a THIRD sibling checker task claiming
the same ordinal the same day, on top of the `SocialShareImages`/`MetaTags` collision this doc
already documents. `git merge origin/develop` surfaced the predicted conflict shape exactly:
clean auto-merge on `IWebsiteConnector.cs`/`IWordPressService.cs` (new interface members at
different points in each file didn't collide), but real conflicts on `AuditCategory.cs`,
`AuditRun.cs`, `TechnicalAuditService.cs`'s `OverallScore` array, `Program.cs`'s DI
registration block, and `AuditFixService.cs`'s fix-action switch. Resolved per this doc's own
procedure: kept `SocialShareImages = 11` and `MetaTags = 12` (both already merged/live per this
doc's own prior update), renumbered the newcomer to `MetadataConsistency = 13`. Both suites
green after (1071/1071, 1083/1083).

**New sub-finding not covered above:** `WordPressService.cs` had a THIRD, worse conflict shape
this doc's existing guidance doesn't address — two new technical-fix methods
(`SetOgLocaleAsync` here, `SetSocialImageMetaOverrideAsync` from task 3373) with near-identical
bodies (same `website == null` guard, same `UsesPluginProxy` check, same
`ConfigureHttpClient`/`PostWithRetryAsync` shape — this file's own established convention for
every technical-fix method). Git's line-based diff didn't cleanly conflict at method boundaries
— it interleaved THREE separate conflict blocks (method signature, the `NotSupportedException`
message string, and the payload/POST/log lines) across what should have been two independent,
sequential methods, because the structurally-identical surrounding lines gave the diff
algorithm no anchor to align on. A naive "keep both hunks" resolution on this file would have
produced a syntactically broken merge (mismatched braces / member bodies split across the wrong
method). The safe fix was to ignore the interleaved hunks entirely and manually reconstruct both
methods as complete, separate blocks by reading each side's intent, not accepting either hunk's
literal boundaries. **Takeaway: for any file in this technical-fix family
(`WordPressService.cs`, `WordPressConnector.cs`, `AuditFixService.cs`'s private fix-method
bodies) where two sibling PRs each add a new method following the file's own repetitive
boilerplate pattern, treat interleaved/3-way-split conflict markers as a signal to rewrite both
methods from scratch rather than trying to resolve each hunk in place — verify by building
immediately after, don't trust that "no more `<<<<<<<` markers" alone means the result is
correct.**

This is now the THIRD live confirmation of the core ordinal-collision pattern (3356, and now
3374) — treat this doc's procedure as load-bearing/expected, not a rare edge case, for any
Technical Audit checker task landing the same week as a sibling checker task.

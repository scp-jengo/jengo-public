---
title: A tracking mechanism that writes but never displays is not "done" from the human's side
source: task 869e8vwzm (Jengo AGI, "Add deploy-time version tracking"), round 2 testing-failed
type: pattern
date_integrated: 2026-08-22
tags: [observability, opt-in-wiring-gap, self-deploy, version-tracking, jengo-agi]
relevance_to_jengo: Jengo AGI is both the codebase being edited and the live orchestrator — a
  gap in its own observability directly causes the "can I tell if the deployed instance has
  the latest changes" problem the task description itself named as the root motivation.
---

# A tracking mechanism that writes but never displays is not "done"

## Core Claims

1. PR #50 (task 869e8vwzm, round 1) fully implemented the *write* side of deploy-time version
   tracking: a `<Version>` baseline in the csproj, and `SelfDeployService` pushing a real
   `vX.Y.Z` git tag + persisting `DeployedVersion`/`DeployedCommitSha`/`LastDeploySuccessUtc`
   into `self-deploy-state.json` on every self-deploy.
2. It shipped with a clean build, a merge, and a confident closing comment — but nothing in
   the product ever *read that data back out* anywhere a human could see it. No `/api/version`
   endpoint, no UI element, nothing in the existing per-project version-tracking audit page
   (which audits OTHER managed projects, not this one's own live version).
3. The very next live test round bounced it straight back to `todo`: "testing failed: i cant
   see the version number." The feature was real and worked (the tag existed, the state file
   was correct) — it was simply invisible.

## Key Concepts

- **Write-side vs. read-side of an observability feature.** A tracking/logging/versioning
  mechanism has two halves: capturing the data, and surfacing it. Shipping only the first half
  and treating build-clean + "the data now exists on disk" as done is exactly the gap a human
  tester will bounce back, because "can I see X" is usually the actual acceptance criterion
  even when the task prose only describes the mechanism.
- This is the same failure shape as the **opt-in-wiring-gap pattern** already logged for
  a client-platform (`[[a client-change-create-new-entitytype-opt-in-wiring-gap]]`,
  `[[a client-change-revert-new-entitytype-opt-in-wiring-gap]]`) and SEO God's
  PageAssemblyOrchestrator review — a feature computes/stores something correctly but the
  consuming surface was never wired to read it. Deploy-version-tracking is the same shape one
  layer up: the *producer* (git tag + state file) was complete, the *consumer* (any UI/API)
  didn't exist at all.

## Architecture / Mechanism

- `SelfDeployService.TagAndPushReleaseAsync` computes and pushes the tag; the self-deploy
  helper script writes `DeployedVersion` into `self-deploy-state.json` in the deploy target's
  `AppContext.BaseDirectory` after a successful copy.
- The fix (PR #103): `SelfDeployService.GetVersionInfo()` reads that same state file back
  (falling back to the csproj-baked assembly version when a box has never self-deployed),
  exposed via `GET /api/version`, and rendered as a small pill next to the "JENGO AGI" brand in
  the dashboard header — visible on every tab, not buried in a settings/audit page.
- Verified against the REAL live `self-deploy-state.json` on the deploy target
  (`C:\deployed\jengo-agi`, `DeployedVersion: "v0.1.59"`) copied into a local throwaway run, not
  a synthetic fixture — confirms the read-side matches exactly what the write-side has been
  producing in production the whole time.

## Implications for Jengo

- When a task's own description says "so we can reliably tell X" (here: "reliably tell whether
  a deployed instance actually contains the latest changes"), the acceptance bar is *a human
  can look somewhere and see it* — not merely "the underlying data now exists and is
  computable." Before closing an observability/tracking task, ask explicitly: where does a
  human actually look to check this, and does anything render there?
- For jengo-agi specifically: the dashboard header (always visible, no navigation needed) is
  now the canonical place for "what is this instance, right now" facts — the version pill sets
  precedent for future glanceable status indicators.

## Connections to Existing Knowledge

- [[a client-change-create-new-entitytype-opt-in-wiring-gap]]
- [[a client-change-revert-new-entitytype-opt-in-wiring-gap]]
- [[stale-comment-claiming-shared-content-locates-missing-wiring]]
- `jengoagi-forwardedheaders-auth-bypass-869ejxa11` (unrelated bug, same repo) — both are cases
  where a mechanism was technically present in the code but the actual observable behavior a
  human/operator relies on was never proven to hold end-to-end.

## Actionable Takeaways

- When implementing any "add tracking/logging/versioning for X" task, treat "where is this
  displayed" as a mandatory line item in the plan, not an optional nice-to-have — verify it
  visually (screenshot/curl), not just via a clean build.
- Corroborating, not new: this session's local verification independently reproduced the
  still-open `ClickUpMonitor` empty-`ClickUp:ApiKey` startup crash (task 475, PR #96, open —
  not yet merged) when running the app locally without a real ClickUp key. Confirms PR #96 is
  still needed; no new information beyond confirming the bug is live and unfixed on `develop`.

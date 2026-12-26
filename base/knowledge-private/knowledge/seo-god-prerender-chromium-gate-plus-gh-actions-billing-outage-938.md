---
title: SEO God prerender.mjs unconditional chromium.launch() silently drops hand-authored routes + repo-wide GitHub Actions billing outage
source: task 938 (JengoWork board 1), PR #754, owner/seo-god
type: discovery
date_integrated: 2026-08-29
tags: [seo-god, prerender, playwright, chromium, github-actions, billing, ci, i18n]
relevance_to_jengo: two independent but co-located landmines on this repo that both produce misleading "the code/PR is broken" signals when the real cause is a missing binary / an unrelated billing lapse
---

# SEO God prerender.mjs chromium-gate + GH Actions billing outage

## Core Claims

1. `frontend/scripts/prerender.mjs` used to call `chromium.launch()` **unconditionally**, once,
   before iterating any route — including routes like `/nl` that carry their own hand-authored
   `staticRootHtml` and never touch a browser at all. If the build host is missing a Playwright
   browser binary, `chromium.launch()` throws, the `catch` block returned early, and **every**
   route was skipped — including the ones that never needed the browser in the first place.
2. This is exactly how task 912's Dutch `/nl` prerendered content (real translated title, meta
   description, hreflang, JSON-LD, About/FAQ copy — written correctly in PR #751) never actually
   shipped: the live site kept serving the English root snapshot at `/nl`, indistinguishable from
   "the feature was never built" to anyone checking only the live URL.
3. `owner/seo-god`'s GitHub Actions is entirely blocked by a **billing failure**
   ("recent account payments have failed or your spending limit needs to be increased") as of
   2026-08-29 — every job on every workflow fails in ~2 seconds with a `.github#1` annotation,
   not a real check run. This affects ALL PRs on the repo, not just ones touching prerender code.
4. The build host this repo deploys from is missing `chromium_headless_shell-1208`'s actual
   binary under its Playwright cache (`chromium-1208` is present) — Playwright's default
   `chromium.launch()` resolves to the headless-shell variant, which `playwright install
   chromium` alone does not fetch; you need `playwright install chromium chromium-headless-shell`
   explicitly.

## Key Concepts

- **Hand-authored vs. DOM-scraped prerender routes**: `prerender.mjs`'s `ROUTES` array mixes two
  kinds of entries — plain routes (`/register`, `/terms`, `/privacy`) that get their static HTML
  by launching a real browser and scraping the live rendered DOM, and routes with their own
  `staticRootHtml` (currently only `/nl`) that splice in hand-written markup instead, because the
  live React component isn't actually localized yet (that's tracked separately, task 922). Only
  the first kind needs chromium at all.
- **Vacuous CI billing failure**: a GitHub Actions job reporting `conclusion: FAILURE` in ~2
  seconds with zero actual log output and a `.github#1` annotation citing billing is not a real
  test/build failure — treat it as "CI could not run", not as evidence against the PR's diff.

## Architecture / Mechanism

Before the fix, the relevant shape was:
```js
let browser;
try {
  browser = await chromium.launch();
} catch (err) {
  console.warn('[prerender] chromium unavailable, skipping prerender step:', err.message);
  await new Promise((resolve) => server.close(resolve));
  return;   // <-- aborts the WHOLE function, including staticRootHtml routes
}
```
Fixed shape: only launch chromium if `ROUTES.some(r => !r.staticRootHtml)` is true, and inside
the per-route loop, only `continue` (skip that one route) when the route actually needs
`browser` and it's unavailable — hand-authored routes fall through and get written regardless.

## Implications for Jengo

- When a task reports "route X returns HTTP 200 but with the wrong/untranslated content" for a
  **static/prerendered** marketing page (not an authenticated SPA route), check whether the
  content was already written into the prerender script by an earlier task before assuming a
  fresh implementation is needed — the gap may be purely a build-pipeline delivery failure. Grep
  `git log -- <the prerender script>` and `git log --all --grep "<route path>"` first.
- On `owner/seo-god` specifically: do not diagnose a red `gh pr checks`/`statusCheckRollup`
  as a real code problem without first reading the actual annotation text — if every job fails in
  ~2s citing billing, that's a repo-wide outage, not this PR's fault. Verify locally instead
  (`npm run build`, `dotnet test`, etc.) and say so explicitly in the PR/ClickUp comment.
- The billing outage is a `needs input`-class human blocker for anyone who ever actually needs a
  green CI run on this repo (not blocking for this task, since local verification sufficed) —
  worth flagging to the owner if it's still active weeks from now.

## Connections to Existing Knowledge

- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] — same family of
  "missing Playwright browser binary on this host" issue, different failure mode (there it broke
  verification; here it broke the actual production build).
- [[worktree-pending-diff-prior-session]] — this task's worktree held a complete, well-documented,
  uncommitted fix from an earlier same-day session; adopted per that pattern rather than
  re-implemented.

## Actionable Takeaways

- If `gh pr checks`/`statusCheckRollup` on `owner/seo-god` shows all-FAILURE in ~2s, check
  the annotation text for a billing message before spending time on log-diffing.
- `playwright install chromium` alone is insufficient on this build host — always pair it with
  `chromium-headless-shell` for any Playwright-based build/test step that uses default
  `chromium.launch()` (not an explicit `channel:` override).
- A prerender/SSG script's route-iteration loop should always ask "does THIS route actually need
  the browser" per-route, never gate the whole script on one global resource check.

## Update 2026-08-29 (review round — PR #754 merged)

Independently rebuilt PR #754's exact head commit on this same host (chromium genuinely still
unavailable here too, confirming the claim rather than just reading the diff): `npm run build`
completes clean, `dist/nl/index.html` has `lang="nl"`, a real Dutch title/meta/H1, and correct
`hreflang` alternates (en/nl/x-default); `dist/index.html` (root) stays English. `gh pr checks`
on `develop` itself was independently confirmed to fail identically (same `.github#1` billing
annotation), so the pre-existing/non-blocking classification holds. Squash-merged, task → testing.

**New finding this round, not caught by the implementing session:** sibling task 922 (the
deferred "live React i18n" follow-up this PR explicitly named as out of scope) already had its
own PR #756 open at review time, and #756's diff *also* rewrites `prerender.mjs` — it drops the
`/nl` route's `staticRootHtml` branch entirely once `LandingPage.tsx` is genuinely localized, so
it no longer needs the hand-authored fallback this PR's fix was protecting. Both PRs based off
plain `develop` (neither stacked on the other), so this is an ordinary future merge conflict for
whoever reviews #756 next, not a semantic collision — the `needsBrowser`/per-route-skip logic
this PR added stays fully correct and still useful for `/register`/`/terms`/`/privacy`, #756 just
removes /nl's own special-cased branch inside it. Worth a heads-up in #756's review rather than a
surprise: confirm the merged `prerender.mjs` still gates the browser launch on
`ROUTES.some(r => !r.staticRootHtml)` correctly once /nl's own `staticRootHtml` entry is gone (it
naturally will, since the array shrinks) rather than assuming the whole conditional was deleted
along with the branch.

## Update 2026-08-29 (task 922, PR #756 reviewed and merged — the predicted conflict, confirmed)

The predicted merge conflict materialized exactly as described above, on the very next review a
few hours later: by the time PR #756 was reviewed, PR #754 had already merged to `develop`, so
`gh pr view 756 --json mergeable` showed `CONFLICTING` (`compare/develop...756` reported
`status: "diverged"`, 1 ahead / 2 behind). Resolving locally (`git merge origin/develop`)
produced exactly one real conflict — `AGENT_PROGRESS.md` (both PRs appended a session entry to
the same append-only log; resolved by keeping both entries) — and **zero conflict markers at all
in `prerender.mjs`**, confirming the prediction: PR #754's `needsBrowser =
ROUTES.some((route) => !route.staticRootHtml)` line and per-route `if (!route.staticRootHtml)`
skip-guard survived the auto-merge completely intact, and simply started evaluating to `true`
project-wide the moment #756's diff removed `/nl`'s `staticRootHtml` key from its `ROUTES` entry
(a change in a *different* object literal several lines away — no textual overlap for git to even
notice). This is a genuine positive case for the STOWAWAY-SEMANTIC-DUPLICATE-style checks in the
review protocol: two same-day sibling PRs editing the identical file for related reasons, where
the auto-merge is not just textually clean but *semantically* correct, because #754's guard was
written generically (`does ANY route need scraping`) rather than hardcoded to `/nl` specifically.
Confirmed by rebuilding the merged tree fresh (`npm ci && tsc -b && vite build`, clean; `vitest
run`, 195/195) and independently re-verifying live in a real Chromium session (via `vite preview`
+ Python Playwright, since this build host still lacks the `chromium_headless_shell-1208` binary
per claim #4 above — confirmed still true today, `npx playwright install chromium-headless-shell`
attempted and did not resolve it): `/` renders English, `/nl` renders genuinely Dutch text
end-to-end (headline, nav, Sign In→Inloggen), the nav language switcher navigates both directions
correctly, zero console errors. `gh pr checks` on the merged commit repeated the identical
all-FAILURE-in-2s billing pattern from claim #3, independently re-confirmed still failing
identically on `develop`'s own HEAD at merge time — non-blocking, per the existing classification.
**Lesson for future reviews on this repo:** when a review session's own closing note predicts a
specific future conflict and names exactly what to verify once it happens, that note is worth
re-reading verbatim at the point of the predicted conflict rather than re-deriving the analysis
from scratch — it can save the entire "is this conflict safe to auto-resolve" investigation.

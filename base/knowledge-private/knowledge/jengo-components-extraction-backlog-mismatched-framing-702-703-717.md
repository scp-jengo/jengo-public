---
title: jengo-components extraction backlog tickets systematically mis-describe their source
source: JengoWork task 702 refinement session (sibling tasks 703, 717)
type: pattern
date_integrated: 2026-08-25
tags: [jengo-components, refinement, clickup-refinement, source-verification, extraction-cluster]
relevance_to_jengo: Every "jengo-components: Extract X to Y" backlog ticket needs the same verification pass before drafting a spec, or the refined spec ships with a false premise
---

# jengo-components extraction backlog tickets systematically mis-describe their source

## Core Claims

1. The "jengo-components: Extract X to Y" backlog cluster (board 5 SEO God + board 3, at least tasks 702, 703, 717) is auto-generated with a plausible-sounding but unverified description of what the source component does and where it lives.
2. Three-for-three confirmed occurrences of the description being wrong in a different way each time:
   - **703** (TokenBalanceService → dotnet/billing): source was real and located correctly, but coupled to `SEOGodDbContext`/`Hazina.Auth` — needed dependency-injection decoupling, not a blocking issue.
   - **717** (Semantic Cache → node/ai): stated source repo (`jengo-platform-api`) doesn't exist at all under either GitHub org; real source is `jengo-web`, and only on the `develop` branch, not `master`.
   - **702** (OnboardingWizard → react/forms): source component exists at the stated path, but the description's framing ("generic multi-step wizard every SaaS needs — step-tracking, validation, progress indicator") does not match what the code actually is. The real `OnboardingWizard.tsx` is a **hardcoded 4-step WordPress-site-connection flow** (website-url → wordpress-credentials → auth → importing) fused end-to-end with SEO-God-specific dependencies (`useAuth`, `useWebsiteStore`, `/api/wordpress/*`, `/api/websites`) — there is no separable generic wizard engine to copy. jengo-components' own `COMPONENTS.md` "Gaps" section independently confirms this: it lists "Generic SaaS onboarding wizard (React)" as a component that **does not exist in any source project yet** — directly contradicting the backlog ticket's premise that one already exists in SEO God ready to extract.
3. None of these three called for `needs input` / a the owner judgment call. All three were resolved by inspecting the real code/repo, writing the factual correction directly into the refined spec's Technical notes, and still moving to `refined` — consistent with the general "predecessor chain / factual correction ≠ the owner judgment call" refinement principle.

## Key Concepts

- **jengo-components** (`<github-org>/jengo-components`, branch `main`): a shared component library repo with no local checkout on this machine — must be read via `gh api repos/<github-org>/jengo-components/contents/...` (base64-decode) or `GH_TOKEN=$(gh auth token -h github.com -u <ci-account>) gh api ...` (plain `gh auth switch --user <ci-account>` 401s here).
- **`COMPONENTS.md`**: the repo's own catalog, with a `## Gaps (components to build)` section at the bottom listing components the catalog authors know don't exist anywhere yet. This is ground truth to check against BEFORE trusting any extraction ticket's framing — if the ticket describes extracting something that Gaps says doesn't exist, the ticket's framing is wrong, not the catalog.

## Implications for Jengo

Before drafting a spec for ANY `jengo-components: Extract X to Y` backlog ticket:
1. Read the actual source file(s) named/implied by the ticket — don't trust the description's characterization of what the component does.
2. Check `COMPONENTS.md`'s Gaps section for the target category — if the ticket's framing matches a listed gap, that is a signal the "source" doesn't actually contain a generic version of what's being asked for.
3. If the real component is domain-specific with no separable generic core (as here), the correct scope is usually "generalize the proven pattern" (build new code informed by the pattern) rather than "copy and decouple 2-3 dependencies" (the 703/717 pattern) — these are different extraction shapes and the spec's Done-when/Technical notes should say explicitly which one applies.
4. This is a factual-correction case, not a needs-input case — proceed to `refined` after writing the correction into Technical notes, matching 703 and 717's precedent.

## Connections to Existing Knowledge

This is the sixth documented failure mode in the same recurring `jengo-components` extraction-cluster problem (first four numbered explicitly in prior sessions' insights.jsonl entries, same 2026-08-25 date):
- `jengo-components-extraction-cluster-hard-predecessor-676.md`
- `jengo-components-extraction-source-coupling-decoupling-pattern-703.md` (mode: real source, but DbContext/app-singleton coupling)
- `jengo-components-catalog-vs-task-category-mismatch-704.md`
- `jengo-components-extraction-cluster-file-only-on-feature-branch-717.md` (mode: cataloged path missing from default branch, real on a feature branch)
- `jengo-components-extraction-task-stated-source-wrong-repo-718.md` (mode: stated source repo has no such feature at all; COMPONENTS.md's own Source column pointed elsewhere)
- `jengo-components-extraction-whatsapp-premise-wrong-721.md` (mode: task's functional premise itself fabricated - no such product in the stack)
- **This doc (702), sixth mode**: component exists exactly where cited, IS the thing named - but its GENERIC framing is wrong. The real code is irreducibly domain-specific with no separable generic core, independently confirmed by the target repo's own `COMPONENTS.md` Gaps section already listing the generic version as not-yet-built anywhere.
- `refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md` (general precedent-check-first principle for refinement)

## Actionable Takeaways

- Add a standing step to jengo-components extraction refinements: fetch `COMPONENTS.md` fresh via `gh api` before drafting, don't rely on a remembered catalog snapshot (it grows with every sibling extraction task).
- When a source component turns out to be irreducibly domain-specific, don't force a literal copy — write the spec around generalizing the pattern, name the SEO-God-specific pieces that must NOT be copied, and say so explicitly in Technical notes so the implementer doesn't waste a cycle attempting a literal copy that can't compile standalone.

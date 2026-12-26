---
title: Sibling section-removal PRs orphan a positional CTA into a duplicate + dead-field bug
source: task 869egbcg6 / PR #893 (a client-platform, "Search + Ask AI prominent on the homepage")
type: pattern
date_integrated: 2026-08-11
tags: [code-review, merge-conflict, a client-platform, react, wordpress, stowaway-duplicate, stale-positioning]
relevance_to_jengo: extends the existing stowaway-semantic-duplicate review pattern with a
  specific, recurring shape found on this codebase's fast-moving homepage-redesign batch —
  worth checking on every review where a PR's own code comments describe a position ("right
  after X", "above Y") relative to another section.
---

# Sibling section-removal PRs orphan a positional CTA into a duplicate + dead-field bug

## Core Claims

1. A PR that positions a new UI section relative to an anchor ("right after the hero
   cinema") encodes an assumption about page structure that can go stale while the PR
   sits in review, if sibling PRs land in the meantime.
2. When enough sibling "remove section X" tickets land, the anchor itself can disappear —
   and if a *different* sibling task independently simplified some other section down to
   the exact same content the stale PR is about to add, the result is two adjacent,
   textually-identical CTA blocks with nothing differentiating them.
3. Because each PR's insertion sits in a non-overlapping line range from the sections the
   siblings removed, git's line-based conflict detection sees a perfectly clean merge —
   no marker, no warning — for both the duplicate and (if a removed section's own sibling
   PR also deleted a data field the stale PR reads) a silently-broken field reference.
4. The failure only surfaces by re-deriving the CURRENT page structure straight from
   develop's own file content and re-running a real build/typecheck on the POST-merge
   tree — never by reading the diff or trusting an earlier round's "clean" claim.

## Key Concepts

- **Positional CTA**: a UI section whose own code comment states its placement in terms
  of a sibling element ("first thing after X"), rather than being self-contained.
- **Stowaway semantic duplicate** (pre-existing pattern in this codebase's review
  protocol): two sibling PRs defining the same resource in non-overlapping locations,
  invisible to git, wrong at runtime. This pattern is a specific recurring instance of
  that class, triggered by *removal* cascades rather than *addition* cascades.
- **Clean auto-merge false confidence**: a merge with zero conflict markers is evidence
  the *text* didn't collide, not evidence the *result* is correct.

## Key Relations

- Section-removal batch (N sibling PRs, same "meeting review" source) → anchor sections
  disappear one by one → a stale PR's "right after X" comment becomes false without any
  build error, because JSX/PHP happily renders a section wherever it's written regardless
  of whether the comment above it is still true.
- A section-removal PR's own removed block frequently also drops a data field
  (`data.closing` in this case) that only the stale PR still references → dead reference,
  invisible until a correctly-scoped typecheck runs on the merged tree (see the sibling
  TSC-NOEMIT-ROOT-PROJECT-REFERENCES-SILENT-NOOP pattern for why a bare `tsc --noEmit`
  can also fail to catch this).

## Architecture / Mechanism

On `a client-platform`'s homepage, `HomePage.tsx` (React) and `front-page.php` (server
render) are kept in deliberate parity — every homepage feature must land in both. In the
2026-08-10 "meeting review of the homepage" batch, ~15 sibling tickets independently
touched this same pair of files. By the time PR #893 (869egbcg6, "Search + Ask AI
prominent on the homepage") reached review:

- 869egbchf had removed the Hero Cinema + Featured types grid entirely.
- 869egbcj7 had removed the Categories photo grid.
- 869egbckn round 2 had removed the Hero Stats strip.
- 869egbcht had independently simplified the register quick-access bar
  (`.bi-reg-bar`) down to exactly "Search the register" / "Ask the AI" buttons.

PR #893's own `.bi-hero-cta` section — added in round 1/2, positioned "right after the
hero cinema" per its own comment — merged cleanly against all four of the above (each
touched a different, non-overlapping part of the file). The result: `.bi-hero-cta` and
`.bi-reg-bar` sat directly adjacent at the top of `<main>`, both rendering the identical
two-button pill pair, and `HomePage.tsx`'s copy still read `data.closing.chatUrl` — a
field a different sibling PR (#895/#916) had already deleted from `BiHomePageData`.

## Implications for Jengo

- When reviewing any PR whose own code comment states a position relative to another
  section, and the merge pulls in "remove section" commits, do not trust the comment —
  re-read the actual current file structure from develop directly.
- After resolving *any* merge on a shared homepage/landing-page file, grep the whole file
  (not just the touched hunks) for the new section's shared CSS class / button copy — a
  second hit nearby is the tell.
- A correctly-scoped build/typecheck must run on the POST-merge tree, not be inherited
  from a pre-merge round's "clean" claim (this compounds with the existing
  TSC-NOEMIT-ROOT-PROJECT-REFERENCES-SILENT-NOOP finding: two failure modes can hide
  behind the same wrong verification command).
- The fix is often to drop the stale PR's own redundant addition entirely in favor of the
  sibling's simplification (it may already better satisfy the task's own acceptance
  criteria — here, `.bi-reg-bar` was now literally the first content on the page, which
  independently satisfied "immediately visible on landing"), while still checking whether
  any other still-needed piece of the PR (here, a header nav icon) should survive the cut.

## Connections to Existing Knowledge

- [[tsc-noemit-root-project-references-silent-noop-869egbcc1]] — the verification-command
  trap that let this exact codebase's dead-field bug hide for two prior review rounds.
- [[merge-deletion-orphans-sibling-feature-and-stale-comments-869egbchf]] — the mirror
  case (a PR's own *deletion* orphaning a sibling's feature/comment) from the same
  2026-08-10 batch, one PR earlier in the chain (869egbchf itself).
- [[review-cross-task-convergent-pr-superset-869egbckn]] — same batch, same "two sibling
  PRs solve the same problem" shape, but a text-conflicting case with a disclosed overlap;
  this case had zero disclosure and zero conflict marker.

## Actionable Takeaways

- Added a new numbered check (SIBLING-SECTION-REMOVAL-ORPHANS-POSITIONAL-CTA) to
  `jengo-agi`'s `AgentCoordinator.BuildReviewTaskPrompt`, following the codebase's own
  established convention of one example-grounded check per confirmed failure mode.
- When a PR has been open across multiple sibling-PR-heavy batches on a shared page, treat
  a merge that resolves with zero conflicts as a prompt to re-verify structure and
  duplication, not as a green light.

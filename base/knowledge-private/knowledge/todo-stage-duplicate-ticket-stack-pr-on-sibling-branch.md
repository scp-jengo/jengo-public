---
title: TODO-stage duplicate ticket (different title) resolved by stacking a PR on the sibling's branch, then finding the "new" feature already existed under a different name
source: Task 869ceckbk (seo-god, "Google Search Console Integration") vs sibling 869cf620m (PR #622), 2026-08-03
type: pattern
date_integrated: 2026-08-03
tags: [duplicate-ticket, stacked-pr, todo-implementation, feature-hidden-under-different-name, seo-god]
relevance_to_jengo: The existing duplicate-ticket knowledge (refinement-identical-twin-duplicate-tickets.md, duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task.md) covers identical-title twins caught at refinement, and near-identical-ID tickets whose sibling PR is already merged. This case is a third shape: different titles, caught at TODO/implementation time (not refinement), sibling PR still OPEN (not merged) — so the right move isn't "diff the merge" or "flag and gate", it's building only the incremental gap as a PR stacked on the open sibling's own branch.
---

# TODO-stage duplicate ticket resolved via stacked PR + hidden-feature discovery

## Core Claim
A ClickUp task can duplicate another task's scope almost entirely even when:
- the titles differ ("Google Search Console Integration" vs "Google Search Console
  Integration with Rank Tracking"),
- there is no ClickUp `dependencies` link between them,
- the sibling's PR is still **open, unmerged** (not a `git log --grep` hit, not a merged
  commit to diff against) — none of the existing merged-PR-focused duplicate checks apply.

Standard duplicate-detection steps (task-ID search, `gh pr list --search <id>`, topic-keyword
search) only catch this if the keyword search is broad enough. Here, `gh pr list --search
"869ceckbk"` and a case-insensitive `git grep -i "optimize"` (the literal word from this
task's own AC) both came back empty/irrelevant — the sibling ticket's PR title was "Search
Console dashboard + rank tracking", no shared keyword with this task's title at all. What
actually surfaced the sibling was a **topic-keyword PR search on the repo's whole open-PR
list** filtering for "search"/"console"/"gsc" in title or branch name (per the TODO-dispatch
prompt's step (b).3 TOPIC-KEYWORD FALLBACK) — a broader net than an exact-string search.

## What Made This Case Different From Prior Duplicate-Ticket Docs
1. **`refinement-identical-twin-duplicate-tickets.md`** — same title, same body, caught at
   *refinement* (backlog stage), resolved by flagging + gating close-as-duplicate. Doesn't
   apply here: this was a *todo* task already past refinement, titles differed.
2. **`duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task.md`** — near-
   identical *task ID* string, sibling feature already *merged*, resolved by diffing the
   merged commit against what changed since. Doesn't apply here: task IDs weren't
   near-identical (869ceckbk vs 869cf620m), and the sibling PR was still **open**, so there
   was no merged commit yet to diff against — the "gap" had to be read from the sibling
   PR's *diff and body*, not from git history after the fact.

## The Resolution: Stack a PR on the Sibling's Open Branch
Once the sibling PR (#622, task 869cf620m) was found and read in full (`gh pr view --json
files,body`), its body explicitly listed what it built and, critically, **what it reused
from even-earlier PRs** ("A lot of GSC integration already existed on develop... PRs
#193/#194/#253/#270/#605"). Diffing this task's own AC line-by-line against that body left
exactly one genuinely uncovered item: a query-level "Optimize for this" GPT suggestion
action (the sibling covered OAuth, keyword/page tables, dashboard cards — not per-query
optimization).

Because the new feature's natural home (a button on `KeywordsTable.tsx`, calling the
`GET /api/gsc/keywords/{websiteId}` endpoint) only exists on the *sibling's unmerged
branch*, not on `develop`, the correct move was:
```
git worktree add ../seo-god-<this-task-id> -b feat/<this-task-id>-... origin/<sibling-branch>
```
then open the new PR with **`--base <sibling-branch>`** (not `develop`). `gh pr view --json
additions,deletions,files` on the resulting PR confirmed its diff was scoped to only the 9
files actually touched (+531/-3) — not a duplicate of the sibling's diff. This keeps two
independent review cycles clean: the sibling's reviewer sees only their own scope; this
task's reviewer sees only the incremental scope. The dependency ("merge #622 before #625")
was recorded explicitly in `pr-dependencies.md` and the ClickUp comment, since GitHub gives
no structural signal that a PR's *base* is a feature branch rather than `develop` once you're
just glancing at the PR list.

## The Second Discovery: The "New" Feature Already Existed Under a Different Name
Before writing any code for the "optimize" feature, a case-insensitive grep for the literal
word "optimize" across the whole backend/frontend tree returned nothing GSC-relevant. This
looked like confirmation the feature was genuinely new. It wasn't: while writing the new
`OptimizeQueryModal.tsx`, checking the codebase's existing modal components (`find
frontend/src/components -iname "*modal*"`) surfaced `TitleVariantsModal.tsx`, already wired
into a *different* existing page (`KeywordRankingsPage.tsx`) via `POST /api/titles/{id}/
generate-variants` and `POST /api/titles/{id}/experiments` — a full GPT title-suggestion +
apply-to-WordPress + **14-day CTR before/after tracking** pipeline
(`TitleVariantController`/`TitleExperiment`). This is functionally almost exactly this
task's "Optimize → Apply → Track CTR improvement over 2 weeks" acceptance criterion, just
named around "title variants" and "experiments" instead of "GSC optimize".

**Lesson:** a keyword grep for the task's own vocabulary ("optimize") is not sufficient to
rule out a pre-existing feature — the existing implementation may use entirely different
domain language (here: "title variant" / "experiment" instead of "optimize" / "suggestion").
Before building a suggestion→apply→track pipeline from scratch, search laterally by
*shape*, not just by *keyword*: grep component directories for modal/panel patterns that
take a "current X, suggest better X" shape (`find ... -iname "*modal*"`, `-iname
"*suggest*"`, `-iname "*variant*"`), and grep controllers for anything that already POSTs to
OpenAI with a similar "improve this text" system prompt (`ContentEnhancementService.
ImproveSelectionAsync`, `AIMetadataService`, `TitleVariantController.GenerateVariants` were
all found this way). This search family — "what already does a GPT-based rewrite of X" — is
reusable across tasks that ask for "AI-suggest a better title/description/copy for Y".

## The Non-Duplicative Resolution
Rather than either (a) re-implementing the full apply/track pipeline a second time under
`/api/gsc/`, or (b) abandoning the new endpoint entirely and just reusing
`TitleVariantsModal` as-is (which doesn't use GSC metrics as prompt context and doesn't
suggest a meta description — genuine gaps vs. this task's AC), the shipped design:
- Kept a **new, narrower** `SearchConsoleOptimizationService` / `POST /api/gsc/optimize/
  {websiteId}` for the "suggest" step, because it adds something the existing pipeline
  doesn't: the GSC metrics (impressions/clicks/CTR/position) as GPT context, plus a meta
  description suggestion.
- Reused the **existing** `/api/titles/{websiteId}/experiments` endpoint unchanged for the
  "Apply & Track" step, since duplicating a working, already-tested 14-day CTR-tracking
  system would be pure waste.

## Actionable Takeaways
1. When a topic-keyword PR search surfaces a sibling with an OPEN (not merged) PR covering
   most of this task's scope, read the sibling PR's body in full before writing any code —
   it usually states explicitly what it built and what it reused, which is the fastest way
   to find the genuine remaining gap.
2. If the remaining gap's natural UI/API home only exists on the sibling's unmerged branch,
   `git worktree add -b <new-branch> origin/<sibling-branch>` and open the new PR with
   `--base <sibling-branch>`, not `develop`. Verify the resulting PR's diff is scoped to only
   your own files (`gh pr view --json files` should NOT show the sibling's files) before
   posting it. Record the merge-order dependency in `pr-dependencies.md` and in the ClickUp
   comment — nothing else surfaces it.
3. Before implementing an "AI-suggest an improvement to X" feature from a task's own
   vocabulary, grep laterally by UI/service *shape* (existing modal/panel component names,
   existing "ImproveXAsync"/"GenerateVariants"-style service methods) in addition to the
   task's own keyword — the existing implementation may use different domain language
   entirely.

## Connections to Existing Knowledge
- `refinement-identical-twin-duplicate-tickets.md` — same-title twin caught at refinement;
  this doc's sibling case is different-title, caught at todo/implementation.
- `duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task.md` — near-ID-string
  twin with an already-merged sibling PR; this doc's sibling PR was still open.
- `stacked-pr-base-deleted-auto-close-recovery.md` — another stacked-PR case; that one covers
  recovery when the base branch gets deleted out from under a stacked PR, complementary to
  this doc's "how to correctly create" the stack in the first place.

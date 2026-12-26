---
title: Two open sibling PRs implementing the same feature under the same symbol names — merge the sibling BRANCH, don't just ship a residual gap
source: JengoWork task 728 (SEO God, example.com Person schema disambiguation) vs. sibling task 764 (PR #707)
type: pattern
date_integrated: 2026-08-26
tags: [duplicate-work-avoidance, git-merge, pr-cross-referencing, seo-god, wordpress-plugin, in-flight-sibling-pr, option-name-collision]
relevance_to_jengo: sibling to overlapping-sibling-task-ship-residual-gap-not-full-reimplementation-769.md — covers the case where "ship only the residual gap and avoid the sibling's files" is NOT possible because both PRs define the same method/option names in the same file
---

# Two open sibling PRs implementing the same feature under the same symbol names — merge the sibling BRANCH, don't just ship a residual gap

## Core Claims

1. Two ClickUp tasks (728: "add explicit Person schema + on-page bio copy for name
   disambiguation", 764: "add Person JSON-LD to the homepage") described the same underlying
   feature from different framing (broad content+schema ask vs. narrow schema-only ask). Both
   were implemented independently, by different sessions, on separate branches — 764 merged
   `develop` and went further: it live-deployed to production via a surgical FTP patch and had
   an open PR (#707) sitting in `review` status, never yet merged to `develop`.
2. `git log --all` (not `git log origin/develop`) makes a NOT-yet-merged sibling branch look like
   it's part of develop's history if you don't check `git merge-base --is-ancestor <sha>
   origin/develop` explicitly — `--all` walks every local ref, not just the one you named.
   Confirmed trap in this session: a first pass concluded task 764 was "already merged" purely
   from `--all` output, and only the explicit ancestor check caught that it was actually an
   open, unmerged sibling PR.
3. Unlike `overlapping-sibling-task-ship-residual-gap-not-full-reimplementation-769.md` (where
   the two overlapping tasks turned out to split cleanly into independent halves — detection vs.
   generation — that could ship as two non-conflicting PRs), THIS pair defined the exact same
   private method (`get_person_schema()`), the exact same WordPress option names
   (`seo_god_optimizer_person_name`, `_job_title`, `_same_as`), and the exact same admin-UI
   settings section in the exact same files. There was no way to "avoid touching the sibling's
   files" — the two implementations were the same code with different scope, not two
   independently addressable halves.
4. The correct move was to `git merge origin/develop` AND `git merge origin/<sibling-branch>`
   into the working branch (two separate merges, sibling branch second), then hand-resolve the
   resulting conflicts by keeping the sibling's ALREADY-LIVE, production-proven design choices
   (its URL-validated `sameAs` sanitizer, its "opt-in once Full Name is filled in" gate) and
   layering this task's additional fields (company/location/specialties/bio/image, `worksFor`/
   `homeLocation`/`knowsAbout`, `@id` graph-linking, a visible bio shortcode) on top — rather
   than either (a) closing one PR outright without merging its logic, or (b) implementing this
   task's version standalone and letting the two collide later when both eventually merge.
5. Because the sibling's PR had ALREADY been live-deployed to production with real configured
   data (name/jobTitle/url/sameAs), the merged design had to preserve that exact contract
   (same option names, same enable-when-name-is-set semantics) rather than introducing a second,
   incompatible enable gate that would have silently disabled the already-live feature once this
   PR's code eventually shipped.
6. After merging, both original standalone test files needed reconciliation against the merged
   shape (missing WP-stub functions like `trailingslashit()`, one test's "enabled but no name"
   case became untestable once the redundant enable-flag was dropped) — treat this as expected
   work, not a sign the merge went wrong.
7. Left an explicit comment on the sibling's PR (#707) recommending it be closed once the merged
   PR lands, and a companion ClickUp comment on the sibling task (764, still at `review`) cross-
   referencing the consolidation — without touching that task's own status, since ownership of
   that review belongs to whoever picks it up next, not to this session.

## Key Concepts

- **Symbol-level collision vs. topic-level overlap**: the residual-gap pattern (769) applies
  when two PRs address the same broad topic but touch disjoint code (detection vs. deployment).
  This pattern applies when two PRs define the identical function/option/class names in the
  identical file — there is no residual gap to ship separately; the code IS the same code.
- **Merge the sibling branch, not just develop**: `git merge origin/develop` alone leaves an
  in-flight sibling's changes entirely invisible until IT also merges, at which point the two
  independently-developed definitions of `get_person_schema()` collide for real, in a much less
  informed context (whoever resolves that merge conflict, likely a human, has no memory of either
  PR's design rationale). Merging the sibling branch NOW, while both design rationales are fully
  available, produces a much better-reasoned consolidation.
- **Preserve live production semantics as the tie-breaker**: when one sibling's field names/gate
  logic is already live with real user-configured data, that contract wins over a purely
  code-review "which design is cleaner" preference — changing it would silently regress a
  feature that's already working in production.

## Key Relations

- `git log <ref> --all -- <path>` is misleading for "is this already merged" questions;
  `git merge-base --is-ancestor <sha> origin/develop` is the actual test.
- A consolidated PR that absorbs a sibling's branch should say so explicitly in its own body
  (crediting the sibling task/PR by number) and leave a reciprocal note on the sibling PR/task,
  so a reviewer landing on either one understands the relationship without re-deriving it.
- Test-file reconciliation after a symbol-level merge is not optional — both original standalone
  test suites encode real regression coverage for behavior a human already validated (764's
  `person_url` override, URL-validated `sameAs`) or plans to (728's richer field set) — dropping
  either one silently loses real coverage.

## Implications for Jengo

- Before assuming an implemented-but-not-yet-PR'd task is "clean, no conflicts, safe to build on
  develop alone," check whether ANY other open branch/PR on the same repo touches the same
  target file(s) with a topically-related name — the topic-keyword PR search from `github-multi-
  account-workflow.md`/step (b) of the TODO protocol is what surfaces this, not just the task-ID
  search.
- When it does, diff the two implementations at the symbol level (same private method name? same
  option name? same admin UI section?) before deciding whether this is a residual-gap situation
  (769) or a merge-the-branch situation (this doc). The tell: can you point to a set of files/
  lines you could ship WITHOUT touching anything the sibling PR already changed? If yes → 769.
  If no → this pattern.
- When merging a sibling branch, don't blindly prefer either side's design — reconcile toward
  whichever side is closer to already-live production behavior, then layer the other side's
  genuinely additive value on top.

## Connections to Existing Knowledge

- Sibling pattern, opposite resolution: `overlapping-sibling-task-ship-residual-gap-not-full-
  reimplementation-769.md`.
- Related git-history trap: the `--all` ancestor-check gap is a new, narrower instance of the
  general "verify claims against origin, not a convenient log query" discipline in
  `refinement-verify-technical-claims-against-origin-not-stale-local-checkout.md`.

## Actionable Takeaways

- Add `git merge-base --is-ancestor <sha> origin/<base>` as the explicit check whenever a
  `git log --all` or `git branch --contains` result is about to inform an "already merged"
  conclusion.
- When two sibling PRs collide at the symbol level, merge the sibling branch into your own
  working branch (in addition to develop), hand-reconcile, and leave a comment on both the
  sibling PR and sibling ClickUp task pointing at the consolidated PR — don't leave two PRs that
  will conflict on whichever merges second.

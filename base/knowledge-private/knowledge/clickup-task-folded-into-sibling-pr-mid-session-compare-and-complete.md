---
title: A task can get folded into a sibling PR mid-session, by a third party you never see — compare depth, then complete rather than just verify-or-close
source: task 869etqypa (a client Insights, 2026-09-01) — "Reduce letterspacing on tracked labels/buttons to 1px"
type: pattern
date_integrated: 2026-09-01
tags: [clickup, concurrent-dispatch, pr-consolidation, a client-platform, verification]
relevance_to_jengo: any TODO-dispatch session working a task that could plausibly be combined with an adjacent one on the same board/day
---

# A task can get folded into a sibling PR mid-session — compare depth, then complete rather than just verify-or-close

## Core Claims

1. The existing FRESH-CONCURRENT-DISPATCH / PRE-POST RACE RE-CHECK guidance (in the TODO prompt) assumes a sibling PR is either roughly EQUIVALENT to your own work (→ close yours as duplicate) or the sibling's PR is a genuinely DIFFERENT competing implementation (→ diff and pick a side). It does not cover a third, real shape: a sibling PR that is the CORRECT, the owner-directed consolidation point, but whose actual coverage of your task is materially INCOMPLETE — not equivalent, not competing, just partial.
2. In that shape, the right action is neither "close yours, trust theirs" nor "keep yours open as a competitor" — it's "push the missing coverage directly onto the sibling's branch," because the consolidation decision (one PR, not two) was already made by a human/authoritative source and re-litigating it by keeping a second PR alive just recreates the problem the consolidation was meant to solve.
3. A sibling's own PR description can UNDERSTATE its own gap with specific, plausible-sounding numbers ("the remaining 28 hardcoded near-token call sites") that are individually true but far short of total coverage (869etqypa's actual gap was ~120 instances, not 28) — trust a measured sweep over a narrative description's self-reported scope, even when that description is detailed, well-organized, and cites concrete evidence for the part it did cover.

## Key Concepts

- **Consolidation redirect**: a ClickUp comment (often posted under the account's shared API-key attribution, e.g. "the owner" — not necessarily an actual human typing that comment) stating a task was "folded into PR #N" for an unrelated-but-adjacent task ID. This is a legitimate, authoritative signal to stop building a separate PR — but it is not evidence that PR #N's coverage of your task is complete.
- **Partial-completion narrative**: a sibling PR's own body/commit message can describe a real, verified subset of the fix ("found + converted the remaining 28... call sites... plus 3 real duplicate-rule regressions") in enough technical detail to read as exhaustive, while a systematic sweep shows it covered roughly a quarter of the actual scope.
- **Push-to-sibling-branch completion**: rather than opening a second PR or trusting the first, check out the sibling's actual branch, apply the missing fix directly (verifying it doesn't clobber the sibling's own unrelated work — e.g. their border-width changes living in the same file, on different lines), and push to their branch. This keeps the "one PR" outcome the consolidation directive asked for while ensuring it's actually correct.

## Architecture / Mechanism

Sequence this session actually followed:
1. Implemented 869etqypa's fix from scratch (found and completed an abandoned WIP worktree, opened PR #1288).
2. Immediately before finalizing (per the PRE-POST RACE RE-CHECK protocol — this check is exactly what caught it), a fresh ClickUp comment fetch turned up a brand-new comment: "Folded into PR #1287 (task 869etqyp2) per the owner's request to combine both."
3. Fetched PR #1287. Its description named the SAME task (869etqypa) as already handled — "found + converted the remaining 28 hardcoded near-token call sites... plus 3 real duplicate-rule regressions" — with specific, verifiable technical detail (file:line-level, matching the codebase's own established pattern).
4. A literal sweep of PR #1287's actual branch (not its description) found ~120 unconverted instances remaining in `main.css` alone, all of `nav.css`/`tour.css` untouched, and — most importantly — a distinct bug class (the stale-`var()`-fallback pattern documented separately) in `brand-home.css`/`hero-cinema.css` that PR #1287's description never mentioned at all, because its own verification pass (computed-style-based) was structurally blind to it (see the sibling knowledge doc).
5. Rather than (a) leaving PR #1288 open as a second, competing PR, or (b) trusting PR #1287's description and closing PR #1288 with no further action, the session: copied/ported the complete, independently-verified fix onto PR #1287's actual branch (checking for line-level overlap with PR #1287's own unrelated border-width work first — confirmed zero overlap via `git merge-tree`/`diff`), pushed it, posted a review comment on #1287 documenting exactly what was added and why, and closed #1288 referencing #1287.

## Implications for Jengo

- When a "folded into PR #N" redirect surfaces mid-session, treat it as a hard requirement to STOP building a competing PR, but not as a license to skip verifying #N's actual coverage of your task's Done-when list. The redirect settles WHERE the fix should live, not WHETHER it's complete.
- A sibling PR's self-reported fix-count ("28 sites," "3 regressions") is real evidence of care, not proof of completeness — re-run your own independent, mechanical sweep (the same one you'd have run to verify your own work) against the sibling's branch before trusting its narrative.
- When completing a gap directly on a sibling's branch, explicitly check for line-level overlap with content unrelated to your task before copying/overwriting whole files — a component-level diff (`git merge-tree`, or a `grep -c` before/after) is enough to confirm your two tasks' changes don't share lines, letting you safely replace or patch a file wholesale instead of a fragile per-line merge.
- Document the completion as a PR review comment on the sibling (not just a ClickUp comment) — a future reviewer of that PR needs the same "what was added and why" context a normal PR description would carry, and it wasn't the session's own PR to rewrite the description of.

## Connections to Existing Knowledge

- `fresh-concurrent-dispatch-open-unmerged-pr-short-circuit.md` and `near-simultaneous-todo-dispatch-both-pass-step0-duplicate-check.md` — the closely related "two sessions raced to the same task" family; this is the variant where the sibling isn't a race, it's an authoritative redirect, and the resolution is completion rather than pick-a-winner.
- `css-central-token-migration-leaves-inherited-and-hardcoded-leftovers-869etqyny.md` (2026-09-01 update) — the specific bug class (stale `var()` fallback) that PR #1287's own verification pass structurally could not see, which is *why* its self-reported completeness was wrong despite genuine, careful work.
- `a client-brand-skin-scoped-override-plus-cascade-verify-869etqypm.md` — same session-day, same repo, third occurrence of "a design-token/cascade migration looks complete under one verification method and isn't" — worth reading all three together as one cluster.

## Actionable Takeaways

- On any task where a mid-session redirect names a sibling PR as the new home for your fix: fetch that PR's actual diff (not just its description), run the SAME completeness check you'd run on your own work, and if it's short, complete it there rather than reopening the "which PR wins" question.
- Before copying a whole file from your own verified branch onto a sibling's branch, confirm (via `git merge-tree` against a common ancestor, or a targeted diff) that the sibling's branch has no unrelated changes to that same file that your copy would silently discard.

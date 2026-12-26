---
name: a client-insights-breakpoint-followup-3589-predecessor-branch-line-drift
description: Refining a CSS-audit follow-up task on a client-platform whose file:line citations already look stale against develop -- check whether they were written against an unmerged predecessor PR branch before assuming ordinary unrelated-commit drift
---

# Task 3589: breakpoint-cluster follow-up refined, predecessor PR not yet merged

Task 3589 ("small-desktop breakpoint cluster 860/900/960/980/1000px") is a
follow-up to task 3130 (PR #1512, "define 4 breakpoint tokens"). Its cited
`main.css:8603` etc. line numbers did not match current `develop` at all
(actual `860px` sites there were at completely different lines). The cause
wasn't ordinary post-audit drift from unrelated commits landing in between --
PR #1512 is **still open**, not merged (`gh pr view 1512` showed
`state: OPEN`, `mergedAt: null`). The audit that produced 3589's line numbers
was run against the `fix/3130-breakpoint-consolidation` branch, which has its
own formatting-normalization diff (`@media` header whitespace/ordering) not
yet present on `develop` -- so of course the line numbers don't line up
against develop's copy of the same file.

**Why this matters:** this repo already has an extensive documented history
of ordinary line-number drift (see the dozen+ "line numbers in the task have
drifted, grep instead" notes in CLAUDE.md's headless-verify pattern list).
This is a distinct sub-case worth telling apart: before assuming "just
normal drift, grep by value instead" for a follow-up ticket, check whether
the parent/predecessor task's PR is actually merged yet
(`git merge-base --is-ancestor <predecessor-commit> origin/develop`). If it
isn't, the follow-up's own file:line citations may be measured against the
predecessor's unmerged branch state, not develop -- which also means the
follow-up's implementation work is blocked on that PR merging first (a real
HARD PREDECESSOR for Done-when), not just cosmetically affected.

**How it was handled:** refined normally (grep-by-value instead of trusting
line numbers, as usual), named PR #1512 as an explicit HARD PREDECESSOR
checkbox rather than routing to `needs input` (per the standing
predecessor-chain guidance -- sequencing information, not a the owner
judgment call), and cross-checked the citation convention (`--bi-bp-tablet`
/ `--bi-bp-desktop`, literal px value + trailing comment) plus the
documented-exception pattern (tokens.css ~L343-352) directly from the
predecessor branch's `tokens.css`, since that convention doesn't exist on
develop yet either.

See also: the general "line numbers drift, grep instead" pattern already
extensively documented in `jengo-system-private/CLAUDE.md`'s headless-verify
list, and `jengo-knowledge-private/knowledge/refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md`
for the HARD PREDECESSORS-vs-needs-input distinction this refinement applied.

## Update 2026-09-17 (task 3587, sibling follow-up: phone sub-tier cluster 390/400/420/480)

PR #1512 is now MERGED (`gh pr view 1512` — `mergedAt: 2026-09-17T09:04:29Z`), so
the HARD PREDECESSOR blocker this note originally described is resolved for
every remaining follow-up ticket from the 3130 audit family, not just 3589.
Re-diffing task 3587's five cited `@media` locations against `origin/develop`
after the merge found the drift is narrower than the "whole ticket may be
unusable" framing above suggested: `main.css` and `hero-cinema.css` line
numbers matched the original audit citations EXACTLY (390px, 420px, and both
480px sites in `main.css` all landed on the literal cited line). Only
`a client-dashboard.css` had drifted (2257->1856, 4344->3901, 5026->4583) —
consistent with this being the one file PR #1512's own formatting-
normalization diff touched most.

**Takeaway for any remaining sibling ticket in this family** (e.g. the
small-desktop cluster 860/900/960/980/1000, or the 1100/1180/1200 stragglers):
check the predecessor PR's merge status FIRST (`gh pr view 1512`). If merged,
don't assume uniform drift across every cited file — diff each file
individually; a predecessor's formatting pass often touches some CSS files
in a diff family far more than others, so citations in the untouched files
may still be exact.

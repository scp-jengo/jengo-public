---
title: coachingplatform now has a real develop branch (default, ahead of main) — corrects stale "main is trunk" memory
source: task 424, JengoWork board 8, 2026-08-31
type: discovery
date_integrated: 2026-08-31
tags: [coachingplatform, git, branch-topology, base-branch-gate, review-protocol]
relevance_to_jengo: prevents a repeat of the exact main-based-merge drift loop the review protocol's BASE-BRANCH GATE section already names for this repo
---

# coachingplatform develop branch now exists

## Core Claims
1. `<github-org>/coachingplatform` (JengoWork board 8, "Coach OS") now has a real `develop` branch, and it is the repo's **default branch** — confirmed via `gh api repos/<github-org>/coachingplatform --jq .default_branch` -> `develop`.
2. `develop` is ahead of `main` by 11 commits and behind by 0 (`gh api .../compare/main...develop`) — `main` is not stale relative to `develop`; no reconciliation merge was needed before targeting a PR at `develop`.

## Why This Matters
The review protocol text injected into every review-dispatch session for this task carries an explicit, named BASE-BRANCH GATE warning for this exact repo: on 2026-08-30 (PRs #23-#25), agents "pragmatically" targeted `main` because `develop` looked behind, which made `develop` staler still — a self-reinforcing loop that took a manual cross-repo reconciliation to unwind. That incident happened in a window where `develop` may genuinely have been behind or newly created. As of this session (2026-08-31), `develop` is caught up and is the default branch — there is no more excuse to target `main` for a feature PR here.

## Implications for Jengo
- For any future coachingplatform (board 8) task: target `develop`, not `main`, full stop — do not re-derive this from scratch or fall back to `main` because a stale memory says there's no develop branch.
- Before trusting ANY memory's branch-topology claim for a repo that's had recent churn, cheaply re-verify with `gh api repos/<owner>/<repo> --jq .default_branch` + a `compare` call — memories are point-in-time, and this repo specifically has already drifted once.

## Connections to Existing Knowledge
- BASE-BRANCH GATE section of the review-dispatch protocol (jengo-agi prompt template) — already names this repo's 2026-08-30 main-vs-develop drift incident; this doc is the confirmation that the drift has since been fixed.

## Actionable Takeaways
- Updated the stale memory file directly rather than leaving both the old and new claims live.
- No protocol change needed — the BASE-BRANCH GATE check in the dispatch prompt already does the right verification step every time; this was a stale downstream memory, not a process gap.

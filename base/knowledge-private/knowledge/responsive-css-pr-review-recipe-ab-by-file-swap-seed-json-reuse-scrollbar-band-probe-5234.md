---
title: Reviewing a responsive-CSS PR with a width-loop e2e - A/B by file swap, seed.json reuse, scrollbar-band probe (task 5234, PR #61)
source: <github-org>/jengo-knowledge PR #61 review, session 2026-10-10
type: pattern
date_integrated: 2026-10-10
tags: [review, css, responsive, playwright, vite, jengo-knowledge, marketing-machine]
relevance_to_jengo: any review of a "no sideways scroll at width X-Y" or breakpoint change that ships with a Playwright width loop
---

# Verdict context

PR #61 (Brand Strategy map stacked below 1280px, markdown contained at every width) was approved and merged (develop 45fa793). Reproduced on a reviewer-owned throwaway instance: width loop 185/185 on the PR head, 84 failures on develop's CSS, tsc -b + vite build clean. Implementer's claims held; nothing was bounced.

# Reviewer recipe that worked (cheap, no stash, no second checkout)

1. **A/B by file swap.** A vite dev server serves the worktree, so `git show origin/develop:<css> > <css>` (HMR picks it up), rerun the SAME e2e into a separate screenshot dir, then `git checkout -- <css>` and confirm `git status --short` is empty. This proves the loop has teeth (it must FAIL on the old CSS with the ticket's own numbers: map 713px at 601-712, 1280px at 901-1279) and yields the "before" screenshots. Avoid `git stash` (shared across worktrees). In PowerShell, `Set-Content` rewrites line endings (an 800-line diff) - harmless when restored right after, but prefer a bash redirect.
2. **`--compare` false positives from per-run seeding.** `tests/e2e_mobile_layout.py` seeds a project whose slug carries a timestamp and writes `<shots-dir>/seed.json`; a second run into a NEW dir seeds a NEW project, so the header text differs (129 px at the top right of the map) and `--compare` reports a diff that is not CSS. Copy `seed.json` from the first dir into the second (the test reuses it; `--reseed` overrides) before the second run.
3. **Scrollbar-band probe.** Playwright headless hides scrollbars by default, so a width loop cannot see a breakpoint that equals the layout's minimum width. Relaunch with `ignore_default_args=["--hide-scrollbars"]` and a viewport shorter than the page: measured here page 1280 vs visible 1274 at a 1280px window (6px scrollbar), fine from 1290; real Windows scrollbars are ~15-17px so the band is wider. Spec said "1280 unchanged", so it was left as a disclosed open decision (raise to 1304 = 24 + 1256 + 24), not a merge blocker.
4. Read the full-page screenshot with care: fixed bars (the flow bar) show mid-page in `full_page=True` shots - an artifact, not a layout bug.

# Platform facts hit on the way

- JengoWork board 86 `review -> testing`: the PUT first returned 422 `{"gate":"comment", ...}` - the agent's OWN comment must exist before the move (someone else's does not count). Post the single review comment first, then one PUT with `status` + `review_confidence` + `test_confidence` (worked, no `err` body, read-back confirmed).
- `gh` keyring tokens for <ci-account> and <ambient-account> were invalid on this host today (`gh api user` 401); vault entry (`password` field) works as `GH_TOKEN` and authenticates as <github-org>.
- jengo-knowledge deploys are manual (`deploy.py` + `_deploy_ssh.py`, no CI workflows, develop unprotected): merging a PR there ships nothing live.

# Connections

`marketing-machine-lou-5234-map-overflow-shipped-pr61-breakpoint-equals-min-width-so-classic-scrollbar-band-remains.md` (the implementer's note; this doc is the reviewer side), `playwright-headless-hide-scrollbars-zeroes-gutter-and-taskmanager-sidebar-drag-resize-shipped-3783.md`.

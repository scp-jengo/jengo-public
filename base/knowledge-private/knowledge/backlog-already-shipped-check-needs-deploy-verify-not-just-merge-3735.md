---
title: "Already-shipped backlog shortcut needs a deploy check, not just a merge check"
source: "JengoWork task 3735 (Coach OS / coachingplatform, board 8)"
type: "pattern"
date_integrated: "2026-09-19"
tags: [clickup-refinement, backlog, deploy, coachingplatform, shortcut]
relevance_to_jengo: "Refines the skill's SHORTCUT — ALREADY-SHIPPED CHECK, which currently only verifies presence on the default branch before recommending done/testing."
---

# Already-shipped backlog shortcut needs a deploy check, not just a merge check

## Core Claims
1. `clickup-refinement.md`'s ALREADY-SHIPPED shortcut says: if a PR is MERGED and the fix is present on `default_branch`, post a reconciliation comment and move to done/testing. This is correct for repos with CI/CD that deploys on every push to the default branch.
2. It is NOT sufficient for a repo with a manual/scripted deploy step (no `.github/workflows/`, a `tools/*deploy*.py` script instead) — merged-to-develop and live-in-production are two different facts, and the task's own comment thread can already say so explicitly (e.g. "Wacht op deploy naar productie").
3. coachingplatform (Coach OS) is exactly this shape: no GitHub Actions, deploy is `tools/server-deploy.py`, version bumps (`chore: bump version to vX.Y.Z`) happen only when someone runs a deploy. The live `/api/status` endpoint's `versie` field is a cheap oracle for "what's actually live" — compare it against `git log --oneline <default_branch> | grep "bump version"` and check whether the fix's merge commit is an ancestor of the LAST bump commit, not just of the branch HEAD.
4. On a repo like this, moving a fully-merged-but-undeployed fix straight to `testing`/`done` sets a human up to retest against a still-broken production and misdiagnose it as a regression.
5. Deploying it yourself from a BACKLOG-refinement dispatch is also wrong when `develop` has accumulated OTHER already-merged, unrelated feature PRs since the last release — running the deploy script would ship those too, a blast-radius decision beyond this ticket's scope and beyond what a refinement-only session should decide unilaterally.

## Key Relations
- Default-branch presence (git fact) != live/production state (deploy fact) whenever a repo's deploy is a separate manual/scripted step, not CI-on-push.
- A task comment stating "waiting on deploy" is itself the signal to check this before applying the ALREADY-SHIPPED shortcut literally.

## Implications for Jengo
- Before applying ALREADY-SHIPPED and moving straight to done/testing: check whether the repo deploys automatically on push (`.github/workflows/`) or manually (a deploy script/build-agent). For manual-deploy repos, cross-check a live status/version endpoint (or ask what one exists) against the merge commit before trusting "merged" == "shipped."
- If merged-but-not-deployed: reframe the task as a small "deploy + verify" TODO (not a fresh bug spec, not a straight done/testing move) rather than either extreme — this keeps the remaining single, well-defined action visible without either re-diagnosing a solved bug or falsely closing it out.
- Don't self-deploy from a backlog-refinement session if the deploy would bundle other unrelated already-merged work — that's a scope/blast-radius call, route it to `todo` (agent-doable, low-risk once scoped) rather than `needs input` (this isn't a the owner judgment call, deploys are routine cadence here — confirmed by ~weekly version bumps in this repo's history).

## Connections to Existing Knowledge
- Sibling of the SHORTCUT — ALREADY-SHIPPED CHECK in `clickup-refinement.md` (tighten its default_branch-only verification).
- Sibling of the LIVE-INFRA-SYMPTOM shortcut (also distinguishes "code problem" from "deploy/ops problem") but for the opposite direction: infra-symptom is "prod is broken, fix live now"; this is "prod is stale, fix is already coded, don't over- or under-state completion."

## Actionable Takeaways
- Add a `git log <default_branch> | grep "bump version"` (or equivalent release-marker) + live-status-endpoint cross-check as a standard step in the ALREADY-SHIPPED shortcut for any repo without CI/CD-on-push.

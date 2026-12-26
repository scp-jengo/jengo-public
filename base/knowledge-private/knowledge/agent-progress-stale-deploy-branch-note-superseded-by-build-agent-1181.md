---
title: AGENT_PROGRESS.md deploy-branch coordination note can be stale — verify against the actual deploy script
source: JengoWork task 1181 (passwordmanager PR #63 review, 2026-09-04)
type: discovery
date_integrated: 2026-09-04
tags: [deploy, agent-progress, review-checklist, passwordmanager, verification]
relevance_to_jengo: a task's own tech notes pointed at AGENT_PROGRESS.md for "deploy rules
  (rescue-branch situation)"; that note turned out to be three days stale and pointed at a
  branch/mechanism the repo had already moved off of. Cross-checking the actual deploy script's
  hardcoded/default branch resolved it in under a minute and avoided either second-guessing a
  correct `develop`-based PR or wasting effort trying to "fix" the base branch.
---

# AGENT_PROGRESS.md deploy-branch note can be stale — verify against the deploy script itself

## Core Claims

1. `AGENT_PROGRESS.md` entries in this system are not reliably chronological (confirmed messy
   ordering in `owner/passwordmanager`'s own file — a 2026-09-02 entry appears above a
   2026-09-01 "⚠️ COORDINATIE" warning block, which itself appears above older 2026-07/2026-08
   entries). A prominent, urgent-sounding "read this before you deploy" block is not guaranteed
   to be the MOST RECENT guidance just because of its visual placement or emphatic tone.
2. When a task's own tech notes cite AGENT_PROGRESS.md for deploy-branch guidance (here: "deploy
   rules in AGENT_PROGRESS.md (rescue-branch situation)"), and that guidance conflicts with the
   PR's own chosen base branch (the coordination block said to deploy from
   `rescue/staged-approval-gate-20260828` via an msdeploy script; the PR under review targeted
   plain `develop`), do not treat either side as automatically authoritative. Resolve it against
   a THIRD, unambiguous source: the actual deploy mechanism's own configuration.
3. Here that mechanism was `scripts/server/build-agent.py`, run by a Windows scheduled task
   (`PasswordManagerScheduledDeploy`). Its own source states plainly:
   `DEPLOY_BRANCH = os.environ.get('PASSWORDMANAGER_DEPLOY_BRANCH', 'develop')` — confirmed live
   working (task 944, 2026-08-29: a manually-triggered run deployed a `develop` commit and the
   live server's `deploy-marker.json` showed it). This superseded the older msdeploy/rescue-branch
   flow the same file's own AGENT_PROGRESS entries elsewhere say was "now archived/deprecated
   (task 944)" — a claim that is easy to miss since it's not in the loudly-flagged COORDINATIE
   block.

## Key Relations

- A repo can have MULTIPLE deploy mechanisms mentioned across its own history log — an old manual
  msdeploy script (rescue-branch aware) and a newer automated git-pull-based build agent
  (`develop`-based by default) — with no single line in the log stating "the old one is now dead,
  ignore all rescue-branch references above." The deprecation is stated once, in a DIFFERENT
  entry than the one that reads as the live warning.
- The BASE-BRANCH GATE check (develop = integration head, main/master = deploy-only) assumes a
  fairly standard two-branch topology; a repo mid-transition between two different DEPLOY
  mechanisms (not branch topologies) needs one extra grounding step before that gate can even be
  evaluated meaningfully.

## Architecture / Mechanism

Confirmed in `owner/passwordmanager`, task 1181 (PR #63, per-credential approvers):
- `git log` timestamps: `develop`'s HEAD (2026-09-02, PR #62/task 1289) is newer than
  `rescue/staged-approval-gate-20260828`'s HEAD (2026-09-01) and `master`'s HEAD (2026-09-01) —
  a simple recency check on the three candidate branches themselves was the first useful signal,
  before even opening the deploy script.
- `develop` vs `rescue/staged-approval-gate-20260828`: genuinely diverged (`ahead_by: 2,
  behind_by: 21`) — not a simple ancestor relationship, so "just check which one contains the
  other" doesn't resolve it either.
- The deploy script's own `DEPLOY_BRANCH` default plus task 944's own live-verified confirmation
  (commit `7c84709c`, a `develop` commit, showed up in `deploy-marker.json` on the live server
  after a forced run) was the actual ground truth.

## Implications for Jengo

- When a task's tech notes flag "deploy rules in AGENT_PROGRESS.md" as a caveat to check, and
  the file's most emphatic-looking recent note conflicts with the PR's own base branch, spend the
  ~2 minutes to grep the repo for its actual deploy script (`scripts/server/*.py`,
  `.github/workflows/deploy*.yml`, a `publish-*.ps1`) and read its branch default/hardcoded value
  directly, rather than either (a) trusting the loudest-looking AGENT_PROGRESS note at face value,
  or (b) silently ignoring the caveat because the PR's own base branch "looks fine."
- This is a good habit whenever AGENT_PROGRESS.md is used as a hand-off log rather than a
  strictly-ordered changelog — treat any single entry's deploy/branch claim as a claim to
  corroborate against the actual running mechanism, the same way a PR's own root-cause claim
  gets re-derived rather than inherited elsewhere in the review checklist.

## Connections to Existing Knowledge

- Same epistemic stance as the PRIOR-VERIFICATION-CLAIM'S-OWN-GROUND-TRUTH-NEVER-REDERIVED check
  in the review checklist (`jengo-agi/Services/AgentCoordinator.cs`) — a claim embedded in
  project history/documentation is not automatically ground truth just because it reads as
  recent, urgent, or specific.

## Actionable Takeaways

- Added no new checklist item (this is a narrower, one-off resolution technique rather than a
  new bug class) — recorded here so a future passwordmanager review doesn't re-litigate the same
  rescue-branch-vs-develop question from scratch.

---
title: New-repo creation task — verify the delivered tree against the task's OWN named components, not just the delivery comment
source: JengoWork task 3621, jengo-workspace-core v0.1.0 review
type: pattern
date_integrated: 2026-09-19
tags: [review, no-pr-verification, repo-creation, acceptance-criteria, jengo-cloud-workspace]
relevance_to_jengo: applies to every "build a new consolidated repo" task, a recurring shape in the Jengo Cloud Workspace basisrepo chain (3621-3627) and similar infra tasks
---

# New-repo creation task — verify the delivered tree against the task's own named components

## Core Claim

A "build repo X" task (no PR — a root-commit bootstrap, delivered via a ClickUp/JengoWork
comment claiming completion) needs the SAME anti-sycophancy treatment as a PR: independently
clone the tag/commit the delivery comment cites and check it against ground truth, rather than
trusting the comment's own "complete boom" framing. This is the repo-creation-task sibling of
the PR-based NO-PR-LINK-BUT-DESCRIPTION-CLAIMS-COMPLETION check in the review protocol.

## What Was Verified vs What Was Missing

Task 3621 delivered `<github-org>/jengo-workspace-core` (private, tag v0.1.0, root commit
d638494). Independent verification (clone + real `python scripts/lint.py` run, a live
.bak/secret/client-name test case added and removed, `py_compile`/`bash -n` on every file,
repo-wide grep for client terms and dev-server paths) confirmed the delivery was almost
entirely solid: lint genuinely fails on all three violation classes, no client data leaked,
ASCS v4.0 correctly wired as `protocols/MISSION_CONTROL.md` and invoked by both CLAUDE.md and
AGENTS.md, tree matches proposal §3 closely.

One gap survived every mechanical check: the task's own Solution text AND the approved
proposal (§3, the `rules/, skills/, tools/` line) both explicitly name a top-level `skills/`
directory as part of "de complete Jengo-software voor een workspace" — it does not exist
anywhere in the delivered repo (confirmed via `find` + content grep across the whole tree,
zero hits, no mention even as a disclosed deferral in CHANGELOG.md or any of the six
downstream chain tasks 3622-3627).

## Why Lint Passing Didn't Catch It

The repo's own lint script (`scripts/lint.py`) checks for junk/secrets/client-data/JSON/LF/
placeholders — it has no concept of "does the tree contain every component the task asked
for." A green lint run and a clean `py_compile`/`bash -n` pass are necessary but not
sufficient evidence for the first Done-when bullet ("de complete boom zoals in het proposal
par. 3") — that bullet requires a literal component-by-component comparison against the cited
proposal paragraph, which is exactly the "boomvergelijking met het proposal" the task's own
"How to test" line calls for and which no automated check in the repo performs.

## Implications for Jengo

For any future "build/consolidate a new repo" task (recurring pattern in the Jengo Cloud
Workspace basisrepo chain and similar infra work):
1. Don't stop at "does the repo exist and does its own lint/test suite pass" — that only
   proves internal consistency, not completeness against the task's stated scope.
2. Extract every top-level component named in BOTH the task's own Solution/Done-when text AND
   any cited external proposal paragraph, then `find`/`git ls-tree` the delivered repo for
   each one by name. A component present in the prose but absent from the tree, with no
   disclosed deferral anywhere (CHANGELOG, delivery comment, or a downstream chain task's own
   scope), is a real, named gap — not a hypothetical.
3. When the chain has known downstream tasks (e.g. 3622-3627), check each one's own
   description for the missing component before concluding it's undisclosed-and-orphaned —
   it may legitimately belong to a later step.
4. Content-authoring gaps (e.g. "what goes in `skills/`?") are implementation judgment calls,
   not something to invent during review — route back to `todo`, don't fabricate content to
   make the tree comparison pass.

## Connections to Existing Knowledge

Sibling of the PR-based `NO-PR-LINK-BUT-DESCRIPTION-CLAIMS-COMPLETION` and
`BULLET-TAG-VS-FULL-SPEC` checks in the review protocol (jengo-agi review dispatch prompt) —
same failure mode (a claimed-complete deliverable has an undisclosed scope gap against its own
named acceptance criteria), different deliverable shape (a whole new repo's root commit,
not a PR diff).

## Actionable Takeaways

- Repo-creation "review" tasks are ground-truth-verifiable exactly like PR reviews: clone the
  cited tag/commit, run its own verification scripts for real, and additionally diff the tree
  against every component named in the task's own text — don't let "lint is green" substitute
  for "the tree is complete."

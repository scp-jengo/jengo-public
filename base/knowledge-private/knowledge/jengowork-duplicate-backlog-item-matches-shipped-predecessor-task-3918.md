---
title: JengoWork backlog duplicate matched an already-shipped predecessor task (3918 vs 3380)
date: 2026-09-22
project: JengoMail
task: 3918
---

## What happened

Task 3918 ("JengoMail MCP server") was dispatched as a plain BACKLOG refinement. Its title
gave no hint of duplication -- it read like a fresh feature request ("MCP server for
jengomail.a client project.com. Tools: list_emails, get_email, send_email, search_emails,
list_folders, create_draft. Auth: JengoMail API key.").

The existing SHORTCUT -- ALREADY-SHIPPED CHECK in `clickup-refinement.md` only fires on
"Evaluate & merge PR #N"-style titles. This task's title matched none of that pattern, so the
shortcut would never trigger by title inspection alone -- yet the underlying work was already
fully built, merged, and live: task 3380 ("Add an MCP server so external AI tools can log in
and use a scoped API key to access JengoMail") had shipped the identical feature via PR #37
(merged into `develop`), and was already sitting at `testing` status.

What surfaced it: a routine `git branch -a` on the project's ambient clone before starting
codebase investigation showed a leftover local-only branch `feature/3380-mcp-server`
(never pushed, stale, based on an old commit) with commit messages literally saying
"remote MCP server with OAuth 2.1 + consent-bound scoped API keys" -- an unmistakable content
match to 3918's ask. That led to checking `git log origin/develop | grep -i mcp`, which found
PR #37 already merged, and then a live curl probe (`/.well-known/oauth-authorization-server`
returns 200, `/mcp` returns 401) confirmed it was deployed and working, not just merged-but-
undeployed.

## Why the existing shortcut missed this

The ALREADY-SHIPPED CHECK shortcut is keyed on TITLE PATTERN ("Evaluate & merge PR #N"), which
only catches tasks that were explicitly created as evaluate-a-PR follow-ups. It has no
mechanism for catching a duplicate that was independently authored as its own feature request
by a human/process that didn't know a matching task already existed and had already been built.
This is a distinct failure mode from the already-documented duplicate-relocation-race pattern
(`jengowork-863-duplicate-relocation-race-conflicting-canonical.md`) -- that one is about the
SAME task existing under two IDs from a manual cross-tracker move; this one is about two
INDEPENDENTLY-CREATED tasks converging on the same scope, one of which was already finished
before the other was ever refined.

## Generalizable check worth adding to Phase 1 of any backlog/refinement session

Before drafting a fresh spec for a feature-shaped backlog task, spend one cheap check:
`git branch -a` / `git log --oneline --all | grep -i <topic-keyword>` in the target repo for a
branch or merged-PR title matching the task's own stated scope, independent of whether the
task's title looks like an evaluate-merge task. If a match turns up, verify it the same way an
evaluate-merge check would (`gh pr view`, `git merge-base --is-ancestor`, plus a live probe if
the feature has an externally-reachable surface) before concluding it's really the same scope
-- a superficially similar branch/PR name is a lead to verify, not proof on its own.

## Resolution used (this session)

Did not draft a Problem/Solution/Done-when spec. Instead: rewrote the description as a
duplicate-reconciliation record citing task 3380 + PR #37 + the live verification evidence,
posted one consolidating ClickUp comment, and moved status straight to `testing` (matching
3380's own status) -- following the same pattern as the BRANCH-RECONCILIATION and
LIVE-INFRA-SYMPTOM shortcuts (skip the spec template for a fully-verified no-new-PR action).
Hit the expected `review_confidence` 422 on the `testing`-lane gate; set it honestly (92, since
the verification was performed directly this session) and retried once successfully, per the
standard SCORE-GATE 422 HANDLING repair-then-retry-once pattern.

## Reuse

Any BACKLOG dispatch for a feature-shaped task should get one cheap `git branch -a`/merged-PR
grep for the task's own topic keywords before drafting a spec, not just when the title already
looks like an evaluate-merge task. See also `jengowork-863-duplicate-relocation-race-conflicting-canonical.md`
(sibling failure mode: same task, two IDs, vs. this: two tasks, same scope).

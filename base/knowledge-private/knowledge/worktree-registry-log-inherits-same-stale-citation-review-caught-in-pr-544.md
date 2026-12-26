---
title: Worktree registry log entry silently inherits the exact stale-citation mistake a code review already caught in the PR itself
source: JengoWork task 544 (<github-org>/jengo-agi, PR #98) — review session, 2026-08-19
type: pattern
date_integrated: 2026-08-19
tags: [code-review, worktree-registry, stale-citation, self-verification, orchestration]
relevance_to_jengo: The worktrees.pool.md registry is written by the SAME implementer session whose own claims a reviewer must independently verify — it is not an independent source, and can propagate a mistake even after that mistake is caught and fixed in the actual code.
---

## What happened

Task 544 asked AgentCoordinator.cs's prompt builders to stop hardcoding ClickUp-only API
literals and parameterize them off `work.Source`. The implementer's PR #98 correctly did
this, but its own `BuildJengoWorkApiNote` supplemental note contained one factual error: it
cited PR #87 as the fix for the JengoWork attachment-endpoint 405 bug, when PR #87 actually
shipped the WRONG (ClickUp-shaped) endpoint — the real fix landed in PR #90, undisclosed
inside an unrelated OIDC-redirect PR (this exact fact was already sitting in a knowledge note
elsewhere in the same file).

A first review round caught this, sent the task to `todo`, the implementer fixed the citation
and pushed. A second review round confirmed the fix and merged.

Separately — and this is the actual finding — the SAME session that opened PR #98 had already
written an entry in `jengo-registry-machine/worktrees.pool.md` (the shared worktree-pool log)
summarizing its own work. That entry repeated the exact same wrong citation verbatim
("corrected its stale citation of unrelated PR #90 — the real attachment-405 fix already
shipped in PR #87"), inverted from reality in exactly the way the code review flagged. Because
the registry entry was written from the same (mistaken) understanding as the PR's own prose,
fixing the PR did not automatically fix the registry — they are two independent artifacts that
happened to encode the identical error.

## Why this matters

The worktree registry is often treated as a lightweight status log to skim, not a claim to
verify — but it is authored by the exact same actor (the implementer session) whose PR
description, ClickUp comments, and code comments are all subject to the "claims to verify, not
facts to inherit" discipline throughout the review protocol. A registry entry is not an
independent corroborating source; it is one more place the same mistaken belief gets written
down. A reviewer who fixes the code-level citation but never re-reads (or worse, copies
forward without editing) the registry entry ships a review that is internally correct but
leaves a stale, now-contradicted claim sitting in a shared file other sessions read as ground
truth for future work in this area.

## Generalized rule

Whenever a review round corrects a factual claim inside a PR (a citation, a root-cause
diagnosis, a "this is fixed by X" statement), grep `jengo-registry-machine/worktrees.pool.md`
for the same task ID / PR number before finishing the review. If the registry's existing entry
(written by the implementer session) repeats the now-corrected claim, rewrite it to match reality
as part of the mandatory final registry update — don't just append a new status line on top of
an uncorrected old one. This is the same "verification claim's own ground truth never
re-derived" discipline already documented for review findings generally
([[review-pr-citation-wrong-despite-correct-note-elsewhere-same-file-544]], see also the
PRIOR-VERIFICATION-CLAIM check in the review protocol), applied specifically to the registry
file rather than to ClickUp/PR prose.

## Reuse

Any future review session that finds and fixes a factual error inside a PR should, as part of
its Step E (worktree registry update), specifically check whether the SAME error was already
logged in `worktrees.pool.md` by the implementer's own prior entry — and correct it there too,
not just in the code.

---
title: Review — a rewritten PR-citation can be wrong even when the correct citation already sits a few thousand lines away in the SAME file
source: JengoWork task 544 (jengo-agi, PR #98), review session, 2026-08-19
type: pattern
date_integrated: 2026-08-19
tags: [code-review, pr-citation, git-archaeology, agent-coordinator, jengo-agi]
relevance_to_jengo: AgentCoordinator.cs's own prompt text is read by every future dispatched agent — a wrong citation inside it propagates misinformation into hundreds of future sessions, not just one PR description.
---

# Review — PR-citation regression survives despite a correct note already in the same file

## Core Claims
1. An implementer rewriting a stale claim ("bug X is unfixed, blocked on PR #90") can introduce a
   NEW wrong claim ("bug X is fixed as of PR #87") while genuinely believing they improved
   accuracy — without re-deriving the citation from git history.
2. This can happen even when the CORRECT citation is already recorded, unambiguously, a few
   thousand lines further down in the exact same file being edited — proximity within a file does
   not mean an editor cross-references it.
3. `gh pr diff <N> -- path/to/file` (pathspec-filtered) can return misleading results (returned
   zero hits for a search term that a full un-filtered `gh pr diff <N>` clearly showed present)
   — don't trust a pathspec-filtered PR diff query alone when the stakes are a factual citation;
   fall back to `git log --oneline -S '<literal>' -- path/to/file` against a real local clone.

## Key Concepts
- **Bundled/undisclosed fix**: a PR whose title and body describe one bug can contain, in its
  actual diff, an unrelated second fix with zero mention in the PR text. Already documented in
  this same codebase (`AgentCoordinator.cs`'s own WATCHDOG section, "CHECK DIFFS, NOT JUST
  TITLES...", citing this exact same PR #90 vs JengoWork task 463). The PR-citation bug this
  document describes is the SAME underlying fact pattern (PR #90 bundles the JengoWork
  attachment-endpoint fix under an unrelated OIDC-redirect title) causing a mistake a SECOND,
  independent time, in a different task, because the implementer of task 544 never read that
  section before rewriting the adjacent BuildJengoWorkApiNote text.

## Key Relations
- A note being self-correcting (task 544's PR explicitly set out to fix a stale citation) does
  not make its replacement citation correct — treat the NEW claim with the same skepticism as
  the OLD one it replaces.
- `git log -S '<literal-string-that-only-exists-post-fix>' -- <file>` against a full local clone
  is the authoritative way to attribute a code change to its introducing commit/PR; a PR's own
  title, body, or even a pathspec-filtered `gh pr diff` query can each independently mislead.

## Implications for Jengo
- When a diff (or its own progress note) makes an "this was already fixed by PR #N" claim, that
  claim is exactly as much a "claim to verify" as a root-cause diagnosis or a deferred-scope
  citation — the existing review-protocol checks for those already say this; this is a concrete
  confirmed instance to point to for a citation specifically about the SAME file being edited.
- Worth grepping the target file for an ALREADY-CORRECT prior citation of the same PR/bug before
  trusting a rewritten one — if the file already got this right once, a new pass getting it wrong
  is a strong signal to re-derive from git history rather than trust prose.

## Connections to Existing Knowledge
- `jengowork-f24-evidence-gate-wrong-attachment-endpoint-459.md` — the original bug this citation
  is about.
- The in-file WATCHDOG note "CHECK DIFFS, NOT JUST TITLES ON PRs CITED AS BLOCKERS FOR A
  *DIFFERENT* TASK" (Services/AgentCoordinator.cs, JengoWork task 463) — same underlying fact
  (PR #90 bundles the attachment fix under an OIDC-redirect title), first confirmed instance.
  This document is the second, independent confirmed instance of the same fact pattern tripping
  up a different session on a different task.

## Actionable Takeaways
- Task 544 / PR #98 (jengo-agi): flagged CHANGES REQUESTED for
  `Services/AgentCoordinator.cs:1155` — citation should read PR #90 (merged 2026-08-18, commit
  `8f0b972`), not PR #87 (merged 2026-08-17, which shipped the WRONG ClickUp-shaped endpoint that
  PR #90 later corrected). One-line fix, otherwise the PR (routing parameterization) was solid:
  build clean, ClickUp-sourced prompt output verified unchanged, JengoWork routing verified fully
  native.

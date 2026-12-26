---
title: Coach OS TTS (918) and voice-input (917)/streaming (916) are parallel unmerged branches with zero mutual awareness
source: task 918 review (JengoWork board 8, coachingplatform)
type: pattern
date_integrated: 2026-08-29
tags: [coachingplatform, review, sibling-branches, extension-point, integration-gap]
relevance_to_jengo: Coach OS has moved from "one shared PR" to several genuinely parallel feature branches; a review that only checks the branch under review can miss that its own designed extension point has nothing real to plug into yet, and needs a note for whoever merges last.
---

# Coach OS TTS (918) and voice-input (917)/streaming (916): parallel unmerged branches, zero mutual awareness

## Core Claims

1. Task 918 (browser-TTS read-aloud) implemented `useVoorlezen`'s `registreerPauzeHandlers`
   extension point specifically for a future MediaRecorder-based voice-input feature to pause/
   resume itself during TTS playback — correctly noting "Coach OS has no voice-input feature yet."
2. That claim was true on task 918's own branch (`feat/edino-demo-tenant`) at review time, but a
   FULLY IMPLEMENTED voice-input feature already existed on a separate, unmerged sibling branch:
   `feature/917-spraakinvoer` (commit `4b5973c`, "spraakinvoer voor de deelnemer-chat (live
   Whisper-transcriptie + stilte-auto-verzenden)").
3. `feature/917-spraakinvoer` and `feature/916-sse-streaming-chat` both branch from `develop`
   (merge-base `8bc636d`, "Merge pull request #21 from <github-org>/develop") — a DIFFERENT lineage
   than `feat/edino-demo-tenant`, which task 918's own commit sits on. Neither branch is an
   ancestor or descendant of the other.
4. `feature/917-spraakinvoer`'s `frontend/src/lib/spraakinvoer.ts` has zero references to
   `speechSynthesis`, `voorlezen`, `pauzeHandler`, or `TTS` — it was built with no knowledge of
   `useVoorlezen`'s extension point, despite one comment in the same PR's `DriehoeksChat.tsx`
   diff explicitly saying "Zelfde scoping als het voorlezen (TTS)-toggle" (same client-only
   scoping convention as the voorlezen toggle) — awareness of the CONVENTION, not the actual hook.
5. `frontend/src/lib/voorlezen.ts` (the whole TTS file) exists ONLY on `d911723` (task 918's own
   commit) anywhere in this repo's history — confirmed via `git log --oneline --all -- <path>` —
   so there is no duplicate/competing TTS implementation to worry about, just a missing
   integration link.

## Key Concepts

- **registreerPauzeHandlers(start, einde)**: `useVoorlezen`'s own extension point (task 918),
  meant to be called by a future voice-input hook so a MediaRecorder can pause during TTS
  playback and resume after, and so the silence timer resets correctly. Currently un-called by
  anything, by design.
- **Repo now has a real `develop` branch** — this UPDATES the older memory
  clone branch main, no develop") which is now stale: `git log` on `feature/917-spraakinvoer`
  shows a real "Merge pull request #21 from <github-org>/develop" commit. The repo has evolved from
  a single-shared-PR model toward multiple parallel feature branches off `develop`, at least for
  916/917. `feat/edino-demo-tenant` (PR #9, the older long-lived shared branch — see
  `coachingplatform-single-shared-pr-bundles-many-jengowork-tasks`) is a third, independent
  lineage still in active use for other tasks (918 landed there).

## Key Relations

- Task 918's extension point ⊥ task 917's MediaRecorder implementation — both exist, correctly
  built, in the SAME repo, at the SAME point in time, on branches that have never seen each
  other's code.
- Whichever of 916/917 merges into `develop` (or wherever `feat/edino-demo-tenant` eventually
  targets) LAST needs to explicitly wire the two together — this will not happen automatically
  via a clean git merge, since there's no textual overlap for git to flag; it's a missing
  behavioral connection, not a conflict.

## Architecture / Mechanism

`useVoorlezen`'s `registreerPauzeHandlers` is a plain ref-based subscribe/unsubscribe function —
whichever hook merges last (or a dedicated follow-up task) needs to:
1. Import `useVoorlezen`'s returned `registreerPauzeHandlers` in the component that also uses
   the voice-input hook (currently `DriehoeksChat.tsx`, edited independently by both 917 and 918).
2. Call `registreerPauzeHandlers({ start: () => mediaRecorder.pause(), einde: () =>
   mediaRecorder.resume() })` once both hooks are wired into the same component.
3. Confirm `feature/917-spraakinvoer`'s own silence-timer reset logic is re-armed by that same
   `einde` callback, per task 918's own AC #3 ("reset the silence timer").

## Implications for Jengo

- When reviewing one task in a codebase with several genuinely parallel, unmerged sibling
  branches (not just one long-lived shared PR), always check `git worktree list` / `git branch
  -a` for same-board sibling task IDs and diff their merge-bases — a claim like "feature X
  doesn't exist yet" in the reviewed branch can be false on a sibling branch nobody has merged
  yet. This isn't a defect in the reviewed PR (the claim was true for that branch), but it's a
  real, worth-flagging coordination gap for whoever merges last.
- Don't silently correct stale project memory in-line — the `coachingplatform-repo-renamed-...`
  memory's "no develop" claim needs an explicit follow-up correction (queued here).

## Connections to Existing Knowledge

- [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]] — the OLDER shared-PR
  pattern (PR #9), still active for some tasks (918 landed there) alongside this newer
  multi-branch-off-develop pattern (916, 917).
  "no develop branch" is now stale; a real `develop` exists and 916/917 both branch from it.
- `coachingplatform-vite-base-path-plus-sapi-audio-verify-917` — the verification-technique
  knowledge doc for task 917's own review/testing, written same day.

## Actionable Takeaways

- File a note (this doc + the task 918 ClickUp comment) naming the coordination gap so whoever
  reviews/merges 916 or 917 checks whether the other has landed and wires
  `registreerPauzeHandlers` before considering voice-input + TTS "done" together.
  should update its "no develop branch" claim.

## Addendum (2026-09-19) — the coordination gap materialized as total loss, not just a missing wire

The predicted worst case happened, and worse than predicted: **PR #9 (`feat/edino-demo-tenant`)
was later CLOSED UNMERGED** (`mergeable: CONFLICTING` against `main`, branch deleted from
`origin`), never resolved via the "batch merge decision" that
[[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]]'s addendums kept deferring.
Task 918's fully-implemented, independently-reviewed-and-approved commit `d911723` was on that
branch and nowhere else — `git log --all --oneline -- frontend/src/lib/voorlezen.ts` against
`origin` after the closure returns nothing; the only surviving copy was inside a stale local
worktree (`coachingplatform-457-onboarding-werkvormen`, itself checked out from the deleted
branch's tip) that happened not to have been garbage-collected. Meanwhile `feature/917-
spraakinvoer` DID merge cleanly via its own PR #22, landing `useSpraakInvoer` on `develop` with
no TTS awareness at all (confirming point 4 above held all the way to merge) — so `develop`
ended up with voice-input but no read-aloud, and no `registreerPauzeHandlers` caller anywhere.

**Lesson: a reviewed-and-approved PR is not shipped state.** "APPROVED" in a ClickUp comment
(see `coachingplatform-single-shared-pr-bundles-many-jengowork-tasks`'s tasks 431/389/387/410/
398/413) describes the commit's correctness at review time, not its survival — a long-lived
shared branch can still be closed out from under it months later with zero ClickUp trace (no
comment on 918 ever recorded PR #9's closure; it was only discoverable via a live
`gh pr view 9 --json state,mergeable`). When a TODO/review dispatch finds a task whose only
history is an old "PR opened"/"reviewed, approved" comment pair and nothing since, always
live-check that PR's current `state`/`mergedAt` before assuming the feature is either shipped
or still simply pending — `CLOSED` + branch-deleted is a real, silent third outcome distinct
from both.

**Recovery when it happens:** don't try to resurrect the closed branch or cherry-pick the old
commit onto `develop` — by the time anyone notices, sibling components have usually evolved
enough (here: `DriehoeksChat.tsx`/`PubliekeChat.tsx` gained SSE streaming (916) and markdown
rendering, both unrelated to TTS, between `d911723` and the eventual re-implementation) that a
cherry-pick either conflicts badly or silently reverts unrelated shipped work. Cheaper to port
the DESIGN (the old commit's diff is still readable as a spec via `git show <old-sha>` inside
whatever stale worktree preserved it, or from the PR's own diff view on GitHub if the branch ref
is gone but the PR page itself isn't) onto current `develop` from scratch, re-verifying against
whatever landed in the meantime. In this exact case that also closed the original coordination
gap for real: since 917 had since merged, the fresh re-implementation could finally wire
`registreerPauzeHandlers` to a real `useSpraakInvoer.pauzeer()/hervat()` (added new methods,
since 917's merged hook had none) — see PR #75. Verified live via a fake `MediaRecorder` class
in Playwright (`pause()`/`resume()` called exactly around a mocked TTS utterance's
`onstart`/`onend`), closing the gap this doc originally only flagged as a risk.

## Connections (updated)
- [[playwright-mock-getter-only-browser-api-needs-defineproperty]] — the `window.speechSynthesis`
  mocking gotcha hit while re-verifying this exact feature.

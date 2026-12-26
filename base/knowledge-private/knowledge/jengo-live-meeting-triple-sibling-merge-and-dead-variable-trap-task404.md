---
title: jengo-live-meeting task 404 — a PR conflicted TWICE in one review session, and one conflict site had a live dead-variable trap a naive "keep both" resolution would have shipped
source: Task 404 review (2026-08-15, jengo-live-meeting, PR #3 vs siblings PR #4/task 400, PR #5/task 401, PR #2/task 405)
type: pattern
date_integrated: 2026-08-15
tags: [merge-conflict, git, review-protocol, jengo-live-meeting, server.js, dead-variable, port-into-refactor]
relevance_to_jengo: sharpens the existing merge-conflict classification framework with a fifth, dangerous sub-case, and confirms the same-repo same-day-sibling-collision pattern compounds across MULTIPLE rounds within one review session, not just once.
---

# jengo-live-meeting task 404: two conflict rounds, one dead-variable trap

## Core Claims

1. **PR #3 (task 404) conflicted against `master` twice within the same review session**,
   not once. Round 1: two same-day siblings (PR #4/task 400, PR #5/task 401) had already
   merged by the time this PR was reviewed. Round 2: while this session was resolving
   round 1's conflicts and re-verifying, a THIRD sibling (PR #2/task 405) merged, forcing
   a second `git fetch` + `git merge origin/master` before the branch could go clean.
   Confirms and extends `jengo-live-meeting-same-day-siblings-same-anchor-insertion-conflict-task405.md`'s
   prediction that this repo's no-worktree-isolation, direct-to-`master` convention would
   keep producing this shape — but shows it can hit the SAME PR multiple times in one
   sitting, not just once per review. **Always re-check `mergeable`/`behind_by` immediately
   before every `gh pr merge` call, even seconds after a merge commit was just pushed** —
   a fresh sibling can land in that exact window.
2. **A new, dangerous conflict sub-class beyond the four in
   `merge-conflict-orthogonal-additive-vs-port-into-refactor.md`: "concurrent deletion vs.
   surviving reference."** PR #4 (task 400) root-caused and *deleted* a whole feature (a
   `#lang-input` `<select>` + its backing `const language = ...` JS variable) as the actual
   fix for a Whisper mis-transcription bug — not a refactor, a removal. PR #3 (task 404)'s
   own diff never touched that variable's *declaration* line, only a downstream line that
   *used* it (`body: JSON.stringify({ context, language, name: myName })`). Git's 3-way
   merge auto-resolved the declaration's deletion with zero conflict marker (PR #3's diff
   was a no-op relative to base on that exact line), but the USE site did textually
   conflict (both PRs touched that one `body: JSON.stringify(...)` line for different
   reasons). **A resolution that just "kept both sides' intent" — appending `name: myName`
   while leaving `language` in the object literal — would have shipped a live
   `ReferenceError: language is not defined` on every "Meeting starten" click**, since the
   variable that would have supplied it no longer existed anywhere in scope. This differs
   from the existing "port-into-refactor" case (which is about *where* a surviving feature
   moves to, not whether one side's referenced identifier still exists at all) enough to
   warrant its own entry in the recognition table.
3. **A second, related but distinct trap: a genuine "port-into-refactor" case where NEITHER
   side did a clean full rewrite.** PR #3 flattened an existing nested `if (isHost) { if
   (hasAudioSupport) {...} else {...} } else {...}` block down to a flat `if
   (hasAudioSupport) {...} else {...}` (removing the host-only gate on transcription —
   task 404's actual point: every participant, not just the host, can now record). PR #5
   (task 401) concurrently added ONE new line (`task-bar.classList.remove('hidden')`)
   *inside* that same nested structure's `if (isHost)` branch. Neither side is a clean
   "skeleton owner" — one simplified a structure the other was still extending. The correct
   merge required manually re-deriving both PRs' actual intents (per-participant
   transcription vs. host-only UI reveal) and hand-writing a NEW structure — `if
   (hasAudioSupport) {...}` followed by a separate `if (isHost) { task-bar reveal }` — that
   neither original diff literally contained. Reading only the conflict markers here would
   have made it look like a simple either/or choice; it wasn't.

## Detection Method for the Dead-Variable Trap

Before resolving ANY conflict hunk that references a variable/import/DOM-id, grep the
WHOLE merged-so-far file for that identifier's OWN declaration site. If the declaration
sits outside any conflict marker (auto-merged cleanly) and one side of history deleted it
while the OTHER side's conflicting hunk still reads it, "keep both" is unsafe — you must
drop the reference, not just combine it. This is easy to miss because the deletion itself
never shows as a conflict (git only flags textually-overlapping hunks), so nothing forces
you to notice the declaration is gone unless you deliberately check. `node -c
server.js`/`node -c` equivalent catches *syntax* errors but not this — a bare
`ReferenceError` only throws when the code path actually runs (here: only when a user
clicks "Meeting starten", never during a plain syntax check or even most of the test
suite, since the merged Playwright test happened to exercise `createMeeting()` and
would have caught it — but a less thorough test suite would not have).

## Connections to Existing Knowledge

- `jengo-live-meeting-same-day-siblings-same-anchor-insertion-conflict-task405.md` — the
  "easy" orthogonal-additive case on this same repo, same day; this doc is the "hard"
  counterpart confirming both classes coexist across sibling tickets on the same board.
- `merge-conflict-orthogonal-additive-vs-port-into-refactor.md` — the general
  classification framework; this doc proposes a fifth row (concurrent-deletion-vs-surviving-reference)
  for that table.
- `whisper-transcription-prompt-language-bias-869-task400.md` — the implementation-session
  finding for PR #4, whose fix is the deletion side of the trap in claim 2.
- `jengo-live-meeting-host-gated-transcript-and-no-participant-audio-869task404.md` — this
  task's own implementation-session finding, unrelated to the merge but same PR.

## Actionable Takeaways

- On this repo specifically: expect a PR in review to conflict against `master` more than
  once if the board has multiple same-day tickets touching `server.js`/`public/index.html`
  — don't treat a second conflict after already resolving one as unusual or a sign
  something went wrong.
- Generally: whenever a merge conflict hunk references an identifier, verify that
  identifier's declaration still exists in the merged file (not just that the conflict
  markers themselves resolve) before trusting a "combine both sides" resolution — a clean
  auto-merged deletion elsewhere in the same file is invisible unless checked for
  deliberately.
- After resolving, re-run the full test suite (not just a syntax check) on the merged
  tree — a real functional test that exercises the exact code path (here, the Playwright
  test's own `createMeeting()` click) is what actually proves a dead-variable trap wasn't
  shipped, not a lint/syntax pass alone.

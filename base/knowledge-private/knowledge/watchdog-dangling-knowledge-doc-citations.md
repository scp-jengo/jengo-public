---
title: BuildWatchdogPrompt cites ~10 knowledge docs by name that were never actually written
source: task 869ebmeuf watchdog session, 2026-07-31
type: pattern
date_integrated: 2026-07-31
tags: [watchdog, prompt-engineering, knowledge-base, meta, harness-drift]
relevance_to_jengo: Directly affects the reliability of every watchdog session's "read the cited doc for full context" step — the citations currently point at nothing.
---

# Watchdog prompt cites knowledge docs that don't exist

## Core Claims

1. The live `BuildWatchdogPrompt` template (embedded verbatim into every watchdog dispatch) cites
   specific knowledge-doc filenames as "See knowledge/X.md" — several with fabricated-looking
   detail (occurrence numbers, specific task IDs, "Occurrence 5") that reads as if the file
   already contains a maintained history.
2. As of this session (task 869ebmeuf, 2026-07-31), checking `jengo-knowledge-private/knowledge/`
   for every citation in the STEP 1.5/1.6/2 sections of the prompt found **zero of ten** actually
   present on disk:
   - `concurrent-review-merge-race-second-session-finds-work-already-done.md`
   - `review-partial-pr-multi-objective-task-routes-by-residual-nature.md`
   - `testing-failed-same-feature-different-code-path-not-stale-fix.md`
   - `recurring-rotation-checklist-tasks-need-turn-detection.md`
   - `oversized-task-scope-silent-session-death.md`
   - `loop-threshold-counts-linear-pipeline-as-loop.md` (backfilled 2026-08-31, task 344, see
     the sibling doc)
   - `anonymous-type-duplicate-member-sibling-pr-and-worktree-resume.md`
   - `watchdog-live-concurrent-session-detection-before-worktree-edit.md`
   - `epic-tracking-ticket-loop-counter-false-positive.md`
   - `deferred-scope-followup-promise-not-filed.md`
   - `single-review-round-trip-hits-loop-threshold.md` (this one existed nowhere either — created
     this session, see the sibling doc)
3. This is the same failure mode as `deferred-scope-followup-promise-not-filed.md` itself (one of
   the missing files, ironically) — a promise to document, made in prompt/comment text, that
   silently evaporates because nothing forces the write to actually happen.

## Key Concepts

- **Dangling citation**: prompt text that references a knowledge artifact by exact filename and
  describes its contents with specific, plausible detail — but the artifact was never created.
  Reads as authoritative precedent; is actually fabricated-sounding placeholder text that nobody
  followed up on.

## Architecture / Mechanism

Best guess at how this happened: the prompt template's illustrative examples (task IDs, PR
numbers, "Occurrence N" framing) were written directly into `AgentCoordinator.cs`'s
`BuildWatchdogPrompt` as instructional content to teach the pattern-matching behavior — plausible,
specific detail makes the instruction land better for the model reading it. But the corresponding
"now go write knowledge/X.md" step was never actually executed for most of them, and nothing
in the harness validates that a cited filename resolves to a real file.

This is a structural drift between the **prompt layer** (evolves fast, in `jengo-agi`'s own repo)
and the **knowledge layer** (evolves only when an agent explicitly writes to it) — the two are
supposed to be kept in lockstep by the Step A mandatory-final-step protocol, but a prompt author
adding a new detection pattern doesn't automatically trigger someone writing the cited doc.

## Implications for Jengo

- **Before trusting a "see knowledge/X.md" citation in ANY prompt or protocol as a source of
  additional context, verify the file exists first** (this is really just the general
  "Before recommending from memory" discipline applied to the harness's own self-citations, not
  just my own memory files).
- When a watchdog session is the FIRST to actually hit a pattern whose citation is dangling,
  that session should create the missing file — it's the natural moment (the concrete occurrence
  is right there) and it's cheap. Retroactively backfilling all ten from scratch without a live
  occurrence to anchor them is lower value and shouldn't block finishing the actual task.
- Consider (not done this session, out of scope/risk for a single watchdog task): a periodic or
  Step-H-style sweep that greps `AgentCoordinator.cs`'s `Build*Prompt` methods for `knowledge/
  [\w-]+\.md` citations and diffs against what actually exists in
  `jengo-knowledge-private/knowledge/`, flagging drift automatically instead of relying on an
  agent noticing incidentally.

## Connections to Existing Knowledge

- [[single-review-round-trip-hits-loop-threshold]] — the one dangling citation this session
  actually had a live occurrence to anchor, so it got backfilled properly instead of just noted.
- [[deferred-scope-followup-promise-not-filed]] — same failure shape (a documentation promise in
  text that never gets executed), one level up: here it's the prompt template making the promise
  instead of a ClickUp comment.
- [[loop-threshold-counts-linear-pipeline-as-loop]] — the eleventh dangling citation, backfilled
  2026-08-31 (task 344) with a live occurrence.

## Actionable Takeaways

- Flag to the owner (via inbox, if this rises to that bar) that `AgentCoordinator.cs`'s watchdog
  prompt has ~10 dangling knowledge-doc citations — worth a dedicated backfill pass or trimming
  the fabricated-detail illustrative text down to genuinely-abstract pattern descriptions that
  don't imply a maintained file exists.
- Any future session that hits one of the eight still-missing citations with a live occurrence
  should backfill that specific file the same way this session did for the tenth and (task 344,
  2026-08-31) the eleventh.

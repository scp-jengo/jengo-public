---
title: System-prompt instruction collision between same-day sibling PRs (no git conflict)
source: task 604 review session, jengo-live-meeting PR #7 vs sibling PR #6 (task 603)
type: pattern
date_integrated: 2026-08-25
tags: [code-review, llm-prompt-engineering, merge-conflict-class, jengo-live-meeting]
relevance_to_jengo: adds a new finding class to the review protocol used on every ClickUp/JengoWork REVIEW dispatch — this one is specific to repos where an LLM system prompt is assembled from one shared function
---

# System-prompt instruction collision between sibling PRs

## Core Claims

1. When two independently-developed, same-day sibling PRs each add a bullet point to the
   SAME LLM system-prompt string (a shared `systemPrompt()`/`buildPrompt()`-style function),
   git's line-based conflict detection can auto-merge them cleanly with zero conflict marker
   even when the two bullets give the model **contradictory operational guidance** for the
   same real-world question.
2. This is a distinct failure class from the many documented "stowaway duplicate" /
   "sibling-gate-coupling" patterns in the review protocol — those are about deterministic
   CODE behavior (a second CREATE statement, a stale remove_filter priority). This one is
   about **probabilistic instruction-following**: nothing crashes, no test fails, the two
   instructions just compete for the model's attention on a given turn.
3. It is invisible to every mechanical check a review normally runs (build, unit tests,
   even a live LLM call that happens to land on the "right" instruction) because the
   collision is a matter of degree, not a hard branch — a live verification pass done
   BEFORE the sibling merged will report success and tell you nothing about the merged
   state.

## Concrete Instance

`jengo-live-meeting` (<github-org>), single-file `server.js`. Task 604's own PR #7 added a
`Transcript-richtlijn:` block to `systemPrompt()`: *"report a transcript's save location
always as the URL these tools return; never name a local Windows path — that path lives on
the shared meeting server, not the user's device."* This is the entire point of task 604
(root-causing the 2026-08-10 incident where the AI reported a server-local path as if it
were on the user's own machine).

While PR #7 sat in review, sibling task 603's PR #6 merged to master first. It added its
own bullet to the SAME `Vergadering-richtlijnen:` list in the SAME function: *"When asked
about a storage location ('where is this saved', 'show me the path', 'open that folder'):
look the file up with `list_directory`/`read_file` and state the FULL PATH in your answer.
NEVER try to open Windows Explorer..."* — written to fix a completely different bug (the
AI attempting to open a GUI file-explorer window on the server, invisible to the user).

Both bullets are individually correct for the bug they were written to fix. Composed, a
generic "where is this saved" question about the transcript now has TWO competing
instructions: task 604's (report the tool's URL, never a path) and task 603's (state the
full path). `git merge` produced zero conflict — the two bullets landed in non-overlapping
line ranges of the same list. `gh pr view --json mergeable` would have reported `MERGEABLE`
throughout; the collision only surfaces by reading the assembled prompt text as a human (or
model) would, not by reading the diff.

## Detection Method

When resolving a merge/rebase (or reviewing a PR that sat through a sibling merge) on a
repo where an LLM system prompt is assembled by string-concatenating bullets from a shared
function, and BOTH your own PR and a recently-merged sibling touch that same prompt: read
the assembled block whole, not as two separate diffs. Ask specifically: is there a
real-world user question that could trigger either bullet, and do they tell the model to
do different (or contradictory) things? A domain-specific bullet ("for meeting transcripts,
always X") sitting next to a broader generic bullet ("when asked about Y in general, do Z")
is the shape to watch for — the generic one is usually a later addition that didn't know the
specific one existed yet, or vice versa.

## Fix Applied

Added a one-clause exception to the generic (task 603) bullet, pointing back at the
domain-specific (task 604) rule, so an LLM reading the prompt sees an explicit precedence
statement instead of two co-equal, competing instructions:

> "...Probeer NOOIT Windows Verkenner te openen... **Uitzondering: voor het
> meeting-transcript geldt altijd de Transcript-richtlijn hierboven (URL via
> get_full_transcript/save_full_transcript_now/list_past_meetings, nooit een lokaal pad).**"

This was done live, in the same merge-resolution commit, then re-verified (34/34 unit tests
+ 1/1 Playwright on the merged tree) before pushing and merging the PR.

## Implications for Jengo

- Any repo with an LLM-facing system prompt assembled from more than one contributor's
  bullets (jengo-live-meeting is the only repo in the ecosystem with this pattern today,
  per `server.js`'s own `JENGO_TOOLS`/`executeTool()` comment: "only tool-calling pattern in
  the Jengo ecosystem" — but any future repo doing the same is exposed) needs this check
  added to its own review pass whenever a merge/rebase touches that prompt.
- This is NOT solvable by better git tooling — the conflict is semantic, not textual, and
  will never produce a marker. It requires reading the prompt as an addressee would.
- Generalizes beyond this repo: ANY shared natural-language artifact assembled by
  concatenation (a system prompt, a generated onboarding doc, a compliance disclosure) that
  gets edited by independent same-day PRs has this exposure. Code review protocols are built
  around diffing structured, deterministic artifacts (functions, schemas); a prose artifact
  needs a "read the whole assembled text" pass instead of a diff-only pass.

## Connections to Existing Knowledge

- Same underlying trigger (two same-day sibling tasks touching a shared file with no line
  overlap) as `stale-remove-filter` and `sibling-gate-coupling` pattern families in
  `jengo-system-private`'s review checklist — but the failure surface here is prompt
  semantics, not code semantics, so the fix and detection method are entirely different
  (read the text, not the diff).

## Actionable Takeaways

- Added as a new numbered check to `AgentCoordinator.cs`'s `BuildReviewTaskPrompt` (jengo-agi)
  so future REVIEW-dispatch sessions on repos with an LLM system prompt check the assembled
  prompt text after any merge, not just the diff.

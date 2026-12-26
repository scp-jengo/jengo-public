---
title: jengo-live-meeting's action-item extraction prompt still tells the LLM "there is no speaker recognition" -- task 3078 shipped real per-participant name attribution and nobody updated the prompt
source: task 3717 (JengoWork board 6, Meeting Agent), 2026-09-19, refinement session
type: pattern
date_integrated: 2026-09-19
tags: [jengo-live-meeting, stale-instruction, ai-system-prompt, refinement, board-6]
relevance_to_jengo: a new failure class distinct from the stale-doc-comment pattern already documented for this repo -- the rotted claim lives inside a template literal fed to an LLM as ground truth, not in a doc or a code comment a human might stumble on
---

# A shipped feature can be silently defeated by a stale AI-facing prompt, not just a stale doc/comment

## What happened

Refining task 3717 ("Speaker diarization: identify and label each participant by
voice") required understanding jengo-live-meeting's current transcript
architecture. Prior knowledge (`jengowork-meeting-agent-board6-jengo-live-meeting-repo-mapping.md`,
2026-08-12 addendum for task 361) correctly stated at the time: "there is no
per-speaker diarization anywhere in `server.js`... every human utterance is
pushed to `room.transcript` under one generic `speaker: 'Gesprek'` label."

That has since changed. Task 3078 (real name attribution, `lib/identity.js`,
`room.participants` Map keyed by `peerId → {name}`) now tags every transcript
line with the actual speaking participant's self-declared join name
(`server.js:1854/1879/1893`). Reading `docs/mode-and-task-integration-plan.md`
alone would still say "no diarization" -- a stale-doc instance already covered
by this repo's existing pattern docs.

## The new finding

`DRAFT_EXTRACTION_SYSTEM_PROMPT` (`server.js:1293`), the system prompt fed to
GPT for the action-item/agenda extraction pipeline (task 405), still contains:

> "Er is geen sprekerherkenning -- het transcript labelt elke menselijke
> uitspraak generiek als 'Gesprek'; je mag actiepunten dus niet aan een
> specifieke persoon toeschrijven tenzij een naam letterlijk in de tekst
> genoemd wordt."
> (There is no speaker recognition -- every human utterance is generically
> labeled 'Gesprek'; you may not attribute action items to a specific person
> unless a name is literally mentioned in the text.)

But the transcript text this prompt is applied to (`stripTranscriptMarkdown()`
output, sourced from `saveTranscript()`'s `**[time] {speaker}:** {text}`
rendering) DOES carry the real per-participant name on every line, post-3078.
The LLM is being actively instructed to distrust and discard information that
is now accurate -- not a missing feature, a **shipped feature whose own
consumer was never told it shipped**. The result: action items extracted from
a meeting where names are known are never attributed to anyone, defeating the
entire point of task 3078's work for this specific downstream consumer.

## Why this is a distinct failure class

The existing "stale doc/comment" pattern for this repo
(`server.js:469`'s false "the owner's own machine, full access" comment,
`docs/mode-and-task-integration-plan.md`'s stale diarization claim) assumes a
human reader might eventually re-read the doc/comment and notice the drift.
An AI system prompt is different: **it is consumed exclusively by an LLM that
has no basis to doubt it** -- the model can't independently know the claim is
wrong the way a developer skimming a comment eventually might. A stale
instruction baked into a prompt template silently and permanently overrides
correct data the model is simultaneously being shown, with no error, no test
failure (existing tests check upload/extraction mechanics, not prompt
semantics), and no visible symptom beyond "attribution just never works" --
which reads as a missing feature, not a contradiction bug.

## Actionable rule

Whenever a feature that changes what "shape" of data flows through the system
ships (here: transcript lines gaining real speaker names), grep for consumers
of that data across THREE places, not just code and docs:
1. Code that reads/writes the data shape directly.
2. Human-facing docs describing the data shape.
3. **Any LLM system/instruction prompt that describes the data shape to an AI
   consumer** -- these are easy to miss because they're usually deep inside a
   template literal or constant string, far from the code that actually
   changed, and grep for the FEATURE name won't find them (search for the
   OLD/negated claim instead, e.g. "geen sprekerherkenning" /
   "no speaker recognition" / "cannot attribute").

This generalizes beyond jengo-live-meeting to any repo with LLM-facing system
prompts describing data invariants (SEO God's audit checkers, jengo-agi's
agent prompts, any RAG/tool-calling system prompt asserting "X is not
available/tracked/known").

## Disposition applied

Refined task 3717 to (a) fix the stale prompt line + the stale doc note, (b)
fix a second, genuinely separate gap (system-audio capture silently blending
a second audio source into the local participant's own name), both buildable
now with no open decision, and (c) posted a Decision proposal comment (options
A/B/C + recommendation) for the harder, decision-gated remainder -- true
acoustic diarization for a shared-mic/one-device-many-speakers meeting, which
needs either a new paid vendor account (AssemblyAI/Deepgram, no vault
credential exists) or a heavy self-hosted ML dependency (pyannote.audio; this
server has no GPU). Moved to `needs input` per the owner's own standing
preference for genuine either/or decisions (task 1573).

## Connections

- `jengowork-meeting-agent-board6-jengo-live-meeting-repo-mapping.md` -- the
  2026-08-12 addendum's "no diarization" finding for task 361 is now
  superseded by task 3078; this doc's own board-6 addendum trail should be
  read as a timeline, not a snapshot of current truth.
- `jengo-live-meeting-screenshot-timeline-leaks-into-stripTranscriptMarkdown-1343.md`
  -- same generic-parser/shared-consumer failure family (a new producer
  silently breaks an existing consumer's assumptions), but that instance is
  pure code (a regex with no exclusion), while this one is a natural-language
  instruction inside a prompt -- worth keeping as sibling entries since the
  detection method differs (grep the parser vs. grep the prompt text for
  stale claims).
- `iam-system-task449-coachapp-verified-plus-autodeploy-detector-false-positive.md`
  -- different mechanism, same root lesson: a string asserting a fact about
  the system is not the same as the fact being true; verify against the live
  data path.

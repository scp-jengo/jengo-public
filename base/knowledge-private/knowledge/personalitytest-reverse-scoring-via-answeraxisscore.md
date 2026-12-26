---
title: Personalitytest reverse-scoring is expressible via AnswerAxisScore — no schema change needed
source: refinement of ClickUp task 869cyq5xc (Eysenck EPQ placeholder replacement)
type: discovery
date_integrated: 2026-04-18
tags: [personality-test, psychometrics, data-model, over-engineering, schema-expressivity]
relevance_to_jengo: Prevents phantom schema migrations on any future refinement of a scientifically-scored instrument (16PF, MBTI, MMPI-style, PID-5, HEXACO) in the personalitytest project.
---

# Personalitytest reverse-scoring lives in score values, not a schema flag

## Core Claims
1. The `AnswerAxisScore` table in `owner/personalitytest` stores `(AnswerId, AxisId, Score decimal(10,4))` with a unique constraint on `(AnswerId, AxisId)`.
2. Reverse-scored Likert items can be encoded by inverting the per-answer Score polarity on the primary axis — e.g. for a reverse item, the answer "Helemaal mee eens" contributes 1 to the axis and "Helemaal mee oneens" contributes 5.
3. Consequently, there is **no need** for an `IsReverse` / `Inverted` boolean on `Question` or any migration.
4. `ScoringService.CalculateResults()` does a straight `GroupBy(AxisId).Sum(Score)` — polarity is already data, not logic.

## Key Concepts
- **Per-answer-per-axis score**: one decimal per (answer, axis) pair. Expressive enough to encode forward scoring, reverse scoring, cross-axis contributions, and weighting — all as data.
- **Phantom migration**: adding schema columns to express a property the existing schema can already represent. Cost: migration risk, new code paths, backwards-compat branches. Benefit: none.

## Key Relations
- If `AnswerAxisScore.Score` is continuous and per-axis, THEN any linear scoring transform on an item is expressible as data.
- If a boolean on Question would only flip the polarity of scores on that item's axis, THEN that boolean is redundant with per-answer axis scores.

## Architecture / Mechanism
Schema (from `backend/Models/AnswerAxisScore.cs`, `Question.cs`, `Axis.cs`):
```
Tests 1─N Axes           (Axis.TestId)
Tests 1─N Questions      (Question.TestId)
Questions 1─N Answers    (Answer.QuestionId)
Answers N─M Axes via AnswerAxisScore (Score decimal, unique on AnswerId+AxisId)
```
`ScoringService` sums `AnswerAxisScore.Score` grouped by `AxisId`. A reverse item flips its answers' scores (5,4,3,2,1) → (1,2,3,4,5). Done.

## Implications for Jengo
- **On refinement**: when a task says "add real EPQ/16PF/MMPI content" and the Explore agent suggests "add IsReverse boolean + migration", push back — encode polarity in the seed instead.
- **Acceptance criteria**: for any scientifically-scored instrument, the content test should assert at least one reverse-scored item per axis (verifiable by inspecting the min/max answer scores per question).
- **Seed pattern**: reverse items live in the same SQL seed file; no code path change.

## Connections to Existing Knowledge
- Related to the general Jengo principle in `CLAUDE.md` — "Don't add features, refactor, or introduce abstractions beyond what the task requires."
- Counterpoint to `squash-merge-commit-bundling.md` in that this is about over-engineering at the schema layer rather than the commit layer.

## Actionable Takeaways
1. On any personalitytest content-refinement task, do NOT propose an `IsReverse` column.
2. When seeding a psychometric instrument with reverse items, write the reverse polarity into `AnswerAxisScore` rows in the seed file.
3. Add a check to the content test: "every axis has ≥1 item with inverted score direction" — this guarantees reverse-scoring is actually present.

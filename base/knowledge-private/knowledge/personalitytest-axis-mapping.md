---
title: Personalitytest schema — Questions has no AxisId
source: Task 869cyq5x8 refinement (CPI placeholder content), repo `owner/personalitytest`
type: discovery
date_integrated: 2026-04-18
tags: [personality-test, schema, db, refinement, content-tasks]
relevance_to_jengo: Future content/refactor tasks on personalitytest must use the right join path to attach a question to its axis, or generated SQL/admin-API specs will be wrong.
---

## The fact

`backend/Models/Question.cs:7` declares only `Text` (plus PK). There is **no `AxisId` foreign key on Question**. The relation runs:

```
Question (1) ── (N) Answer ── (N) AnswerAxisScore ── (1) Axis
```

`ScoringService.cs:32-44` confirms scoring is computed by joining `UserAnswers → Answer → AnswerAxisScore` and then summing by `AxisId`. The CPI seed file `backend/Data/SeedCpiTest.sql` follows the same shape — every question gets 5 answers, each answer gets one or more `AnswerAxisScore` rows pointing at the target axis.

## Why it matters

Several backlog tasks (audit-2026-04-18 batch) describe "Questions table with column AxisId" as if it existed. Acting on that description naively produces:

- SQL UPDATEs with `WHERE AxisId = ?` that fail (column does not exist).
- Admin-API specs that call a non-existent `PUT /questions/{id}/axis` endpoint.
- Lookup logic that maps question→axis 1:1 instead of recognising that a question's answers can score on multiple axes.

The correct lookup, when you need "all questions whose answers score on axis X":

```sql
SELECT DISTINCT q.*
FROM Questions q
JOIN Answers a ON a.QuestionId = q.Id
JOIN AnswerAxisScores s ON s.AnswerId = a.Id
WHERE s.AxisId = @axisId
```

When replacing question text in place, **only `Question.Text` changes**; AnswerAxisScore mappings stay valid because AnswerId/AxisId don't move. This is also why the safe migration pattern for content refresh is UPDATE in place, not DELETE+INSERT (which would orphan AnswerAxisScores and lose any user answer history keyed on the old AnswerId).

## Endpoints to use

`backend/Controllers/AdminController.cs`:
- `:252` — `PUT /api/admin/tests/{id}` (test description, image)
- `:537` — `PUT /api/admin/tests/{testId}/questions/{questionId}` (Text only)
- `:655` — `PUT /api/admin/tests/{testId}/axes/{axisId}` (Name, Description)
- `:704` — `PUT /api/admin/answers/{answerId}/scores` (the only place AxisId↔question coupling is set)

## How to apply

Whenever a personalitytest task says "Questions.AxisId" or implies a 1:1 question↔axis link, treat it as a misstatement. Verify by reading `backend/Models/Question.cs` and `backend/Services/ScoringService.cs` before writing the spec, then translate the request into the answer-join shape above.

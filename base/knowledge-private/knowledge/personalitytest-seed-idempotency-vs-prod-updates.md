---
title: Personalitytest seed files are idempotent — prod content refresh needs UPDATEs alongside the seed edit
source: Task 869cyq5xf refinement (HEXACO placeholder replacement), repo `owner/personalitytest`
type: discovery
date_integrated: 2026-04-18
tags: [personality-test, seeds, content-refresh, idempotency, refinement]
relevance_to_jengo: Refining any content task on personalitytest where the seed is already populated in prod. Editing the seed file alone does nothing to live rows.
---

## The trap

Every `SeedXxxTest.sql` in `backend/Data/` opens with an existence guard:

```sql
IF EXISTS (SELECT 1 FROM "Tests" WHERE "Slug" = 'xxx') THEN
    UPDATE "Tests" SET "IsActive" = true WHERE "Slug" = 'xxx';
    RETURN;
END IF;
```

(See `SeedHexacoTest.sql:16-20`, `SeedCpiTest.sql`, `SeedWbtTest.sql`, Eysenck variant.)

Once a test's slug exists in the DB, re-running the seed is a no-op — only `IsActive` toggles. All subsequent INSERTs are skipped. This means: **editing a seed file does NOT propagate to a populated prod DB.** A content refresh needs two artifacts:

1. Edit the seed file (future-deploy correctness).
2. Issue scoped UPDATE statements against the live DB (immediate correctness).

## Why this bites refinement

The natural refinement spec says "edit `SeedHexacoTest.sql` lines 25–48 to replace placeholder content." An implementer who follows that literally and re-runs the seed (or redeploys) sees no change in prod and thinks the work is broken. Worse, they might DROP the test to re-seed, which orphans any user answer history (UserTests, UserAnswers reference the old Test.Id via cascade-delete paths).

## Correct refinement pattern

For personalitytest content-refresh tasks, the spec must call out BOTH:

- Seed-file edits (with exact line numbers) for the canonical future-deploy state.
- Idempotent UPDATEs on prod, scoped by `Slug=<slug>`, joined through `TestId` for child tables (`"Axes"`, `"Questions"`, `"Answers"`, `"AnswerAxisScores"`) — match by stable natural keys like `OrderIndex` that the seed loop establishes deterministically.

Acceptance criteria should assert prod-side state (SELECT on live DB), not just seed-file contents — otherwise reviewers sign off on a file that has no effect on production.

## Connections

- Complements `personalitytest-axis-mapping.md` (Questions have no AxisId FK; join via Answers→AnswerAxisScores).
- Complements `personalitytest-reverse-scoring-via-answeraxisscore.md` (polarity lives in score values, not schema flags).
- Reinforces CLAUDE.md principle: "Every file path in the description is either confirmed-existing or a clear new-file path." Extend to: every DB mutation in the spec must be traceable to a concrete SQL statement, not a vague "re-run seed."

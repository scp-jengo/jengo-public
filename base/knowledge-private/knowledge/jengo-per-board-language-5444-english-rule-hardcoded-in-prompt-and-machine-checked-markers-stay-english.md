---
title: Per-board content language (task 5444) - where English is hardcoded and which literals must stay English
source: JengoWork task 5444 refinement run, 2026-10-20 (code read of taskmanager and jengo-agi develop)
type: discovery
date_integrated: 2026-10-20
tags: [jengowork, taskmanager, jengo-agi, i18n, board-settings, prompts, refinement]
relevance_to_jengo: any future work that makes agent-written text language configurable has to touch the same four places and keep the same literals
---

# Per-board content language: the map

## Core claims
1. "Always English" is not a setting today. It is the `LANGUAGE - ALWAYS ENGLISH (task 3075)` block inside the `AgentCoordinator.ClickUpHumanStyle` constant in jengo-agi, which is interpolated into five dispatch prompt builders, plus the warn-only `OutboundLanguageGuard` (Dutch marker-word heuristic) called at 8 write sites (`JengoWorkMonitor` create/description/comment, `TaskIntakeService`).
2. `TaskIntakeService` is pass-through: it never authors text, so the language rule only has to live in the dispatch prompts and the guard, not in intake.
3. Some English strings are machine-read and must stay English on every board: `**What I need from you:**` is matched literally by `VerifyGateService.InputSummaryPrefix` (gate `input_summary`, task 5426). Translating it would make every needs-input move on that board fail with 422.
4. The UI language (`User.Language`, en|nl, SettingsView) is a different thing from a board's content language. Name and label them apart.
5. Board settings follow one pattern end to end (copy it, do not invent one): `Board` property + closed-set static class with `Normalize` (`BoardModes`), additive `TryExec("ALTER TABLE Boards ADD COLUMN ...")` in `Program.cs` before the PublicId backfill, `BoardDto` + `UpsertBoard` in `BoardsController`, admin-human gate `IamAuthorization.MayOverrideDataGates`, `BoardSettings.tsx` section + `i18n/locales/{en,nl}.ts`, tests next to `BoardModeApiTests`.

## Design choices recorded in the refined spec
- jengo-agi reads the language through the existing `GET /api/v2/list/{id}` (add `language`), cached, failure/unknown => `en`. `TransitionContract` is deliberately NOT extended: a payload-shape mismatch between the two repos is a known way to break every handler dispatch (see the correlation-id knowledge doc).
- The `en` prompt must stay byte-identical (golden-string test) so the feature is invisible until an admin picks another language.
- Recommended effort 5, not 2: two repos, ~16 files, a prompt every agent session uses.

## Side effect worth remembering
A description-only `PUT /task/{id}` on a task that already carries scores flips `refinement_status` to `stale` (the spec hash no longer matches the scored spec) without touching status or any score. A refinement run should say so in its outcome comment so the scheduler re-scores.

## Connections
- jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md (why the outcome had to go in a comment; 5958 still at quotation approval on 2026-10-20)
- Memory: jengowork-handler-session-no-correlation-id-cannot-report-outcome-5958

## Actionable takeaways
- Implementer: follow the 10 numbered steps in the task description; start with the golden-string test for the `en` rule.
- Next refinement of anything prompt-related: grep `ClickUpHumanStyle` first, it is shared by all five builders.

TaskManager score-field extension (adding Urgency to Priority Score, task 4478)
================================================================================

When a refinement task asks to add a NEW dimension to an existing derived score
(here: Priority Score going from `Value/Effort` to `Value*Urgency/Effort^2`),
the "what happens when the new field is unset" design fork does not need a
Decision proposal / needs-input round trip if the codebase already documents
its own convention for missing inputs to that same formula.

TaskManager.Api/Services/PriorityScore.cs's own doc comment says, verbatim:
"0 (not 'not applicable') while either estimate is unset ... no fake ratio for
an unscored task." That is a load-bearing precedent: a new score dimension
(Urgency) should collapse the whole score to 0 when unset too, not silently
default to a neutral multiplier like 1. Grepping a formula's own doc comments
for an explicit null-handling philosophy before treating "what should the
default be" as an open question is generally applicable, not just for this
task.

File map for any future "add a score field" task on TaskManager (all three
existing fields - Value, Effort, Risk - already show the full recipe):
- `TaskManager.Api/Models/Entities.cs` - the WorkItem property + its null-means
  doc comment (Value ~L326, Effort ~L332, Risk ~L336)
- `TaskManager.Api/Services/EstimateScale.cs` - shared Fibonacci scale + Snap()
  for Value/Effort-style fields (Risk uses a plain 0-100 clamp instead - see
  `ClampRisk` in WorkItemsController.cs)
- `TaskManager.Api/Services/PriorityScore.cs` - the one shared formula
  definition (task 1452 pulled it out of the controller specifically so every
  read path shares it)
- `TaskManager.Api/Controllers/WorkItemsController.cs` - native API: ItemDto /
  CreateItem / UpdateItem records + ToDto()
- `TaskManager.Api/Controllers/ClickUpV2Controller.cs` - the ClickUp-v2-compat
  layer. THIS is the endpoint Jengo's own refinement/TODO sessions PUT
  value/effort/risk through (see the refinement skill's Phase 4) - skipping
  it for a new field would silently break Jengo's own scoring workflow, not
  just the native UI
- `TaskManager.Api/Services/VerifyGateService.cs` (~L45-48) - documents which
  score fields are required to leave a refinement-kind lane (Value, Effort,
  IntentConfidence). Risk is deliberately NOT in that gate - a new optional
  score field should follow Risk's precedent (excluded) unless the task
  explicitly asks for gating.
- Frontend: `frontend/src/TaskDetailPanel.tsx` (input + local state),
  `frontend/src/scale.ts`, `frontend/src/color.ts`, `i18n/locales/{en,nl}.ts`

Separately: a refinement description drafted with reference to a real API's
worked example (`dotnet test`, a `curl` round-trip on the exact endpoint,
target field names) ran to 3557 chars against the 2485 hard cap on the first
draft - six sections (Problem/Solution/Done-when/How-to-test/How-to-review/
Technical-notes) with concrete file:line citations eat budget fast. Trim by
merging clauses and dropping restated context, not by cutting a whole
section.

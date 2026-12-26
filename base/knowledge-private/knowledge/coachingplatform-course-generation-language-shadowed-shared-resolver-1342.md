---
title: Course generation used the wrong language because a shared multi-language resolver existed but was shadowed by a private duplicate, and the UI dropdown independently gated which values could even be entered
source: JengoWork task 1342 (coachingplatform / Coach OS), PR #45
type: discovery
date_integrated: 2026-09-04
tags: [i18n, language-resolution, shared-infrastructure, dead-plumbing, ui-gating, coachingplatform]
relevance_to_jengo: recurring bug shape across every multi-tenant/multi-language Jengo project — worth checking for on any "generation used the wrong language" report before assuming the fix needs new plumbing
---

# Course generation used the wrong language because a shared resolver existed but was shadowed

## Core Claims

1. A "generated content is in the wrong language" bug is not always missing plumbing — it can be
   a case where correct, general-purpose plumbing already exists elsewhere in the codebase, but a
   specific call site never got wired to it and instead grew its own narrower, incomplete
   duplicate.
2. Two independent gates can each individually make a feature "impossible", and fixing only one
   leaves the bug fully intact: here, (a) the backend generator's own language-name resolver was
   binary (nl/en only) even though a co-located shared dictionary already had 5 languages, AND
   (b) the frontend dropdown that sets the underlying value only ever offered 2 of those 5 — so a
   coach literally could not select German even after the backend was fixed.
3. When a "wrong field passed" bug report describes two related-looking symptoms (course content
   in the wrong language + a personalized participant-facing flow leaking a different language),
   they can have two DIFFERENT concrete root causes under one umbrella explanation — one a
   dead/shadowed shared resolver, the other a caller that simply never passed an already-loaded
   value through to a function whose signature already accepted it as an optional parameter.

## Key Concepts

- **Course target language vs. tenant/coach interface language vs. learner/participant preferred
  language** — three genuinely distinct language concepts a multi-tenant coaching/education
  platform must keep separate. Content GENERATED for a course (lessons, exam questions) should
  follow the course's own target language. Content GENERATED specifically for one participant
  (a personalized plan) should follow THAT participant's own preferred language, not the tenant's
  interface default. UI chrome/instructions may reasonably follow the tenant or learner's
  interface language. Conflating any of these produces the class of bug this task fixed.
- **Shadowed shared resolver** — a private, per-call-site helper method that duplicates (usually
  incompletely) the job of an existing shared utility, silently preventing callers from getting
  the shared utility's full behavior even though the shared utility works correctly for anyone
  who calls it directly. Here: `CursusAiEndpoints.cs` had `private static string TaalNaam(string
  code) => code == "nl" ? "Dutch" : "English";` sitting right next to `PersonaHulp.cs`'s own
  `TaalNamen` dictionary, which already mapped `nl/en/de/fr/es` correctly — the shared dictionary
  was fully correct and already used elsewhere in the same file's sibling class
  (`PersonaHulp.GeneratieBlok`), just never referenced by this specific helper.
- **UI-level value gating independent of backend capability** — a `<select>` dropdown that only
  offers a subset of the values a backend field/model can legitimately hold. The backend had zero
  validation restricting `Cursus.Taal` to `nl`/`en` (any string saves cleanly), but the frontend
  form component only rendered `<option value="en">`/`<option value="nl">` — so the backend fix
  alone would have been silently unreachable through the normal product surface.

## Key Relations

- A per-generator private duplicate of a shared concern (language names, in this case) is a
  structural predictor of exactly this bug class: whoever wrote the duplicate solved only the
  cases they were thinking about at the time (nl/en, because that's all that existed then), and
  the duplicate never gets updated when the shared version later gains capability.
- The presence of an already-correct, already-more-capable dictionary or helper SOMEWHERE ELSE in
  the same codebase is itself a diagnostic signal, not just a fix ingredient: if a shared resolver
  supports N languages but a specific generator only produces correct output for 2 of them, the
  generator is very likely not calling the shared resolver at all.
- Fixing the backend resolution logic does not imply the feature is reachable — always grep the
  frontend form/control that sets the underlying field for a hardcoded enumeration that may be
  narrower than what the backend now (or already) supports.

## Architecture / Mechanism

Before the fix (coachingplatform / Coach.Api):
```
Cursus.Taal (string, e.g. "de")
  -> CursusAiEndpoints.cs private TaalNaam(code): "nl" -> "Dutch", ELSE -> "English"
  -> LLM system prompt: "All output text must be in {taal}."
```
Any `Cursus.Taal` other than exactly `"nl"` silently resolved to `"English"` in the prompt,
regardless of what the field actually held — a German course produced English (or, once a
separate tenant-wide `GeneratieInstructie` override existed as a same-day band-aid, a confusing
mix depending on which override survived the FINAL-OVERRIDE-vs-user-message anchoring race also
being tuned in the same shipping window).

Separately, the frontend course-editor's language `<select>` hardcoded exactly two `<option>`
elements (English, Nederlands) — so `Cursus.Taal` could not be set to `"de"` through the normal
UI at all, even before considering what the backend would do with it.

Independently, `DeelnemerEndpoints.cs`'s `plan/genereer-toekomstig` endpoint (a coach-triggered,
but participant-CONTENT-generating, personalized-plan generator) called
`tenantCtx.Persona()` with zero arguments, even though the specific participant `d` was already
loaded in scope with their own `d.Taal`. `PersonaHulp.Persona(InstellingenData d, string?
gebruikerTaal = null)` already existed specifically to take an override language — this call site
simply never passed one, so it always fell through to the tenant's own default interface
language regardless of which participant the content was actually for.

## Implications for Jengo

- On any "the AI generated content in the wrong language" bug report on a multi-tenant/
  multi-language platform, check for a shared language-name/language-resolution utility FIRST,
  before assuming new infrastructure is needed. Grep for other language-code→name dictionaries or
  helpers in the same service layer; if one exists and is more capable than the specific broken
  call site, the fix is almost always "delete the private duplicate, point the call site at the
  shared one" rather than "add support for language X."
- Always check the UI form/control that actually sets the affected field, even after confirming
  the backend logic is correct — a hardcoded `<option>` list (or any enum-like frontend gate) can
  independently make a backend fix unreachable. Don't declare the bug fixed on backend evidence
  alone when a human-facing form exists between the human and the field.
- When a bug report bundles two symptoms under one root-cause guess ("probably the same root
  cause — fix both from the shared resolution point"), verify that claim by tracing each symptom
  to its own call site rather than assuming a single shared fix covers both. Here the fix DID end
  up being two distinct changes (shared resolver + a missing parameter pass-through at an
  unrelated call site) that happened to share a theme (language resolution) without sharing code.
- A privately-duplicated small helper (a 1-line binary ternary, in this case) is easy to miss in
  review because it looks trivial and self-contained — it's exactly the kind of "obviously simple,
  surely correct" code that hides an incompleteness bug for months until a use case (a 3rd
  language) it was never written to handle shows up.

## Connections to Existing Knowledge

- **Correction (round 2, same task):** the claim in `Architecture / Mechanism` above that
  `tenantCtx.Persona(d.Taal)` was "the fix" for `DeelnemerEndpoints.plan/genereer-toekomstig` is
  now known to be incomplete — live re-verification with a real OpenAI call showed that endpoint
  still produced 100% Dutch content for an English-language participant even with the parameter
  correctly passed. See `[[llm-soft-language-instruction-loses-to-ambient-prompt-language-1342]]`
  for the deeper mechanism (a soft "answer in X unless..." instruction loses to the ambient
  language of the surrounding prompt and trigger message) and the actual fix that made it work.
- Same family as `[[jengo-components-extraction-cluster-overview]]`-style findings about shared
  vs. duplicated logic across a codebase, though this instance is within a single repo rather than
  across repos.
- Relevant to any future audit of `coachingplatform`'s other AI-generation call sites
  (`ToetsAiEndpoints`, `TrainingAiEndpoints`, `PersoonlijkeTekstEndpoints`, `PlanStapEndpoints`) —
  this task's PR deliberately left several of these untouched because they have no
  course/participant-scoped target-language concept at all (tenant-level content by design); a
  future task giving them one should reuse `PersonaHulp.TaalNaam`/`Persona(d, gebruikerTaal)` from
  the start rather than re-deriving a third private duplicate.

## Actionable Takeaways

- When implementing any fix framed as "audit X for places using the wrong field, fix at the
  shared level, not per-generator": actually grep for a pre-existing shared utility before
  building a new one — the fastest fix is very often "wire up what's already there," and building
  new shared infrastructure when a correct one already exists just creates a second shadowed
  duplicate for someone else to find later.
- Add a unit test directly on the shared resolver (not just an integration/end-to-end test)
  covering every currently-supported code plus one deliberately-unknown code — this is what would
  have caught the original binary-duplicate bug immediately, and it's cheap (6 test cases, no
  hosting/DB/mocking needed for a pure static-dictionary lookup).

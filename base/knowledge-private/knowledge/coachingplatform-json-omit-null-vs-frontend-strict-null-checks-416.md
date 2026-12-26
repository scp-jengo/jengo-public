---
title: coachingplatform's global JSON WhenWritingNull omission silently breaks frontend `!== null` checks
source: JengoWork task 416 (coachingplatform, board 8), PR #18
type: pattern
date_integrated: 2026-08-22
tags: [coachingplatform, aspnet-core, system-text-json, typescript, gotcha]
relevance_to_jengo: recurring, easy-to-miss bug class specific to this repo's backend serializer config; will bite any future session adding a nullable field to a coachingplatform API response and writing straightforward-looking frontend code against it
---

# coachingplatform's global JSON `WhenWritingNull` omission silently breaks frontend `!== null` checks

## Core Claims
1. `backend/Coach.Api/Program.cs` globally configures
   `ConfigureHttpJsonOptions(o => o.SerializerOptions.DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull)`
   — every minimal-API JSON response in this backend OMITS a property entirely when its
   value is C# `null`, rather than serializing it as `"prop": null`.
2. TypeScript code consuming these responses that does a strict `value !== null` (or
   `value === null`) check silently misbehaves whenever the field was actually null server
   side, because at runtime the field is `undefined` (absent), not `null` — and
   `undefined !== null` is `true` in JS.
3. The existing codebase already has the correct, established idiom for this: loose
   equality `value != null` (catches both `null` and `undefined` in one check) — confirmed
   via `grep -rn "!= null" frontend/src` turning up dozens of pre-existing uses in
   `Cursussen.tsx`/`CursussenBeheer.tsx` for exactly this reason. Nothing documents *why*
   though, so a new nullable-field addition can easily reintroduce the strict-equality bug.
4. Confirmed on task 416 (AI cost/budget-limit feature): 7 separate `!== null`/`=== null`
   comparisons across 3 new/touched files (`Instellingen.tsx`, `Admin.tsx`) against newly
   added nullable API fields (`limiet.standaardLimietEuro`, `limiet.maandLimietEuro`,
   `r.maandLimietEuro`, `deelnemer.aiMaandLimietEuro`) all had this exact bug on first
   write — caught only by manually curling the live endpoint and noticing the key was
   *absent*, not `null`, in a JSON response with a genuinely-null underlying value.

## Key Concepts
- **`JsonIgnoreCondition.WhenWritingNull`**: a `System.Text.Json` serializer option that
  drops any property whose value is `null` from the JSON output entirely — the key does
  not appear, as opposed to appearing with a `null` value.
- **Strict vs. loose null check**: `x !== null` only excludes the literal `null`; a field
  that's `undefined` (because the JSON key was never sent) passes right through as if it
  were "not null", flowing into template strings as `"€undefined"` or taking the wrong
  branch of a ternary.

## Architecture / Mechanism
Any endpoint in `backend/Coach.Api` returning an anonymous object or DTO with a
`double?`/`string?`/nullable-reference-type property will, on a genuinely-null value,
produce JSON missing that key. TypeScript's structural typing plus a hand-declared
interface (`number | null`) gives zero compile-time signal that the runtime shape can
actually be `number | undefined` for that key — `tsc` has no visibility into the C#
serializer's own null-handling.

## Implications for Jengo
- When adding a new nullable field to any coachingplatform API response AND writing the
  matching frontend code in the same session, use `!= null` (loose) — not `!== null` —
  for every comparison against that field, matching the codebase's own established idiom.
- After writing such a comparison, a fast live check catches the bug immediately: `curl`
  the endpoint with the underlying value actually set to `null`/unset and confirm the key
  is *absent* from the response, not merely eyeball the TypeScript interface. A
  `tsc --noEmit` pass will NOT catch this — the type declaration (`number | null`) and the
  actual runtime shape (`number | undefined` when omitted) both type-check as compatible
  from TypeScript's perspective, since `!== null` narrowing doesn't care whether the
  non-null branch could also be `undefined`.
- This generalizes beyond coachingplatform: any ASP.NET Core backend project (in this
  org's portfolio or elsewhere) that sets `DefaultIgnoreCondition = WhenWritingNull`
  globally carries the same risk for every nullable field its API surfaces. Grep
  `Program.cs`/`Startup.cs` for this setting before assuming JSON `null` round-trips as
  JSON `null` in a new project.

## Connections to Existing Knowledge
- Distinct from, but adjacent to, the general "opt-in wiring gap" pattern already
  documented (`stale-comment-claiming-shared-content-locates-missing-wiring.md`) — this
  same task (416) independently re-confirmed that pattern too: PR #5's
  `GET /api/ai-gebruik/maandoverzicht` endpoint shipped fully working but was never
  called from any frontend page for ~2 weeks, discovered only by grepping the frontend
  for the endpoint path and finding zero hits.

## Actionable Takeaways
- Prefer `!= null` over `!== null`/`=== null` for coachingplatform frontend code touching
  any nullable API field, and verify with a live curl against a genuinely-null value, not
  just a clean `tsc`/build pass.

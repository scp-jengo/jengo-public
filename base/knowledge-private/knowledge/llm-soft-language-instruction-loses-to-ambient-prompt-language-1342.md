---
title: Correctly threading a language parameter into a soft "answer in X unless..." instruction does not reliably steer LLM output — the ambient language of the surrounding prompt and the trigger message both outrank it
source: JengoWork task 1342 (coachingplatform / Coach OS), PR #45, round 2
type: discovery
date_integrated: 2026-09-04
tags: [llm-prompting, language-resolution, prompt-anchoring, live-verification, coachingplatform]
relevance_to_jengo: applies to any prompt-construction code across Jengo's projects that resolves a per-request/per-user target language via a parameter, not just coachingplatform
---

# A correctly-passed language parameter is not the same as a working language override

## Core Claim

Fixing a "wrong language field passed" bug by making sure the correct value reaches the
prompt-construction function is **necessary but not sufficient**. If that function encodes the
override as a soft instruction with an escape hatch (e.g. "Answer in English, unless the user
clearly writes in another language"), the override can still silently lose to two other signals
that are stronger in practice on real models (measured live on gpt-4o via this project's own
`PersonaHulp.cs` comments, then re-confirmed here): (1) the ambient language of the bulk of the
surrounding system-prompt text, and (2) the language of the trigger/user message that follows it.
Passing the parameter correctly is invisible in code review and in a build-clean/tests-pass
check — the only way this class of bug surfaces is a live LLM call with a real, adversarial
example (a participant language that differs from the tenant default, inside a prompt whose
other instructional text is written in the tenant's own default language).

## What happened here

`DeelnemerEndpoints.cs`'s `plan/genereer-toekomstig` endpoint already called
`tenantCtx.Persona(d.Taal)` — the correct field (`d.Taal`, the specific participant's own
language), passed into a function whose signature already accepted an override
(`PersonaHulp.Persona(InstellingenData d, string? gebruikerTaal = null)`). This was reviewed and
merged as "the fix" for the English-leak seen in a live demo. A later session (this one)
independently re-verified it live, with a real OpenAI key, on a participant whose `Taal` was set
to `"en"` on a Dutch-default tenant: the endpoint still returned **100% Dutch content**.

The mechanism: `PersonaHulp.Persona(d, gebruikerTaal)` appends
`TaalInstructie(taal)` — for `"en"`: *"Answer in English, unless the user clearly writes in
another language."* — near the top of the system prompt. But the rest of that same system
prompt (the `EXTRA OPDRACHT` block describing what to generate, plus the trigger/user message
`"Genereer een nieuw programma voor {naam}."`) was written entirely in Dutch. The model appears
to treat the large surrounding Dutch text as satisfying the instruction's own escape clause
("the user clearly writes in another language" — Dutch, in this case), and answers in Dutch
despite the earlier English instruction.

`ToetsEndpoints.GenereerAnalyse` (a sibling generator in the same codebase, for a different
feature — AI test-result analysis) already had the correct, working pattern and was not
affected by this bug: it repeats `PersonaHulp.SchrijfInTaal(taal)` — the codebase's *strong*
override string ("**IMPORTANT: write the ENTIRE text in X**, even though these instructions are
in Dutch") — **twice**: once appended to the tail of the system prompt, and again inside the
trigger/user message itself. That redundancy (reinforcing in both places) is what actually makes
it reliable; `TaalInstructie` alone, used once, near the top of a large otherwise-ambient-language
prompt, is not.

## Key Concepts

- **Soft instruction vs. strong override, as a spectrum, not a binary.** `PersonaHulp.TaalInstructie`
  ("Answer in X, unless...") is deliberately soft — correct for a genuinely conversational/chat
  context (`GesprekService`, `PubliekEndpoints`) where you WANT the model to adapt to whatever
  language the human actually typed. `PersonaHulp.SchrijfInTaal` ("IMPORTANT: write the ENTIRE
  text in X, even though these instructions are in Dutch") is deliberately strong/unconditional —
  correct for one-shot content GENERATION where the target language is a fixed business
  requirement, not something to infer from conversational cues. Using the soft variant for a
  generation (non-chat) call site is the actual bug class here, independent of whether the
  language value itself was threaded through correctly.
- **Trigger-message anchoring** (already documented in this codebase's own `PersonaHulp.cs`
  docstring, on `GeneratieTrigger`, predating this task): the language of the short
  user/trigger message that follows the system prompt anchors the model's output language more
  strongly than the system prompt's own stated instructions. This was previously only applied to
  the tenant-wide `GeneratieInstructie` override case; this task generalizes it to per-request/
  per-participant language overrides too.
- **A prompt with mixed languages does not "average out" — the model can read the majority
  language as itself being the implicit answer to a soft "unless" escape clause.** This is the
  actual failure mechanism, not a token-budget or truncation issue.

## Architecture / Mechanism (the fix)

Before (broken, but looked correct in code review — field IS being passed):
```
Persona(d.Taal) → system prompt: "...Answer in English, unless the user clearly writes in
                                   another language..." (near top, in English)
                 + EXTRA OPDRACHT: <long Dutch instructional text>          (majority language: Dutch)
Trigger message: "Genereer een nieuw programma voor {naam}."                (Dutch)
→ Output: Dutch, regardless of d.Taal == "en"
```

After (reinforced with the codebase's own already-proven-correct pattern from
`ToetsEndpoints.GenereerAnalyse`):
```
Persona(d.Taal) → system prompt: same soft TaalInstructie near the top (harmless, left as-is)
                 + EXTRA OPDRACHT: <same Dutch instructional text>
                 + SchrijfInTaal(resolvedTaal)                              (strong, at the tail)
Trigger message: "Genereer een nieuw programma voor {naam}. " + SchrijfInTaal(resolvedTaal)
→ Output: correctly in resolvedTaal (live-verified: en → English, nl → Dutch)
```

The fix is NOT "replace `Persona(taal)`'s soft instruction with a strong one everywhere" — that
would break the genuinely conversational call sites that need to adapt to whatever language a
human actually typed. It is "for one-shot GENERATION call sites specifically, append the strong
`SchrijfInTaal` override at the very end of both the system prompt and the trigger message, in
addition to (not instead of) the softer ambient `Persona(taal)` instruction."

## Implications for Jengo

- When reviewing (or being reviewed on) a "wrong language/personalization field" fix across ANY
  Jengo project, "the correct value is now passed into the function" is not sufficient evidence
  the bug is fixed if that function's own effect on the LLM is a soft/conditional instruction.
  Demand (or perform) a live call with a real, differing-from-tenant-default value before
  trusting a build-clean + tests-pass PR on this exact bug class — this is precisely the kind of
  defect that is invisible without hitting a real model.
- Before writing a NEW generation-language fix in any codebase, check whether that same codebase
  already has a call site doing this correctly (as `ToetsEndpoints.GenereerAnalyse` did here) and
  copy that pattern exactly, rather than re-deriving a "should be good enough" version from the
  softer building block. A working reference implementation sitting nearby, unused by the buggy
  call site, is itself a strong signal — same shape as
  `[[coachingplatform-course-generation-language-shadowed-shared-resolver-1342]]`'s "shadowed
  shared resolver" finding, but one level deeper: here the SHARED resolver itself
  (`PersonaHulp.Persona`) was called correctly, and the gap was in which of two available STRENGTH
  LEVELS of instruction it produces.
- Any future audit task phrased as "verify the fix is in the shared layer, not per-generator" is
  not fully discharged by grepping for "does every relevant call site call the shared function"
  — a call site can call the correct shared function with the correct argument and still not work
  in practice if the shared function's default behavior is soft. The audit needs a live check, not
  just a call-site grep.

## Connections to Existing Knowledge

- Corrects/extends `[[coachingplatform-course-generation-language-shadowed-shared-resolver-1342]]`,
  written from round 1 of this same task before this deeper issue was found — that document's
  claim that `Persona(d.Taal)` alone was "the fix" for `DeelnemerEndpoints.plan/genereer-toekomstig`
  is now known to be incomplete; the parameter pass-through was necessary but the instruction
  strength was also wrong.
- Same family as `[[coachingplatform-content-language-vs-interface-language-1342]]` (the
  three-way content/interface/participant-language distinction) — this document is about a
  different, orthogonal failure mode (instruction STRENGTH, not which value gets passed) that can
  affect a call site even after the value-routing problem that first document describes is fixed.

## Actionable Takeaways

- For any one-shot content-generation LLM call (not a chat) where the target language is a fixed
  requirement rather than something to infer conversationally, always reinforce the language
  instruction in BOTH the system-prompt tail AND the trigger/user message, using the STRONG
  ("write the ENTIRE text in X") phrasing — never rely on a single soft instruction placed once,
  regardless of where in the prompt it sits.
- When a codebase already has one correctly-working example of this pattern, treat it as the
  canonical reference and copy it verbatim (parameter names, phrasing, placement) rather than
  writing a new variant — consistency here is what makes the next audit of "does every generator
  do this correctly" a fast visual grep instead of requiring a fresh live-verification pass per
  call site.

---
title: A hand-rolled "prefer exact match, else fallback" chain can permanently skip its preferred branch when only one side of the comparison is lowercased
source: task 918 (Coach OS / coachingplatform, PR #75), 2026-09-19
type: pattern
date_integrated: 2026-09-19
tags: [javascript, typescript, case-sensitivity, dead-code, code-review-gap, fallback-chain]
relevance_to_jengo: recurring shape wherever code picks "the best of several candidates" via a
  chain of `.find()`/`.filter()` calls with a preferred-exact-match branch before a looser
  fallback branch — worth recognizing on sight in review, since it never throws and the
  fallback branch quietly absorbs every case, including the ones the preferred branch should
  have caught.
---

# Dead preferred-branch bug: mixed-case template literal in a case-insensitive comparison

## Core Claims

1. A common pattern for "pick the best match, else fall back to something looser" is:
   ```ts
   candidates.find((c) => c.key.toLowerCase() === exactTarget) ??
   candidates.find((c) => c.key.toLowerCase().startsWith(loosePrefix)) ??
   undefined
   ```
   This only works if `exactTarget` is ALSO fully lowercased. If `exactTarget` is built from a
   template literal that mixes a lowercase variable with an uppercased copy of that SAME
   variable (e.g. `` `${p}-${p.toUpperCase()}` `` where `p` is already lowercase), the result
   is a mixed-case string (`"nl-NL"`) being compared against something that is *always* fully
   lowercase (`c.key.toLowerCase()` → `"nl-nl"`). The strings can never be equal — the
   "preferred, exact match" branch is dead code from the moment it's written.
2. This is invisible in review unless you actually evaluate the comparison, because both sides
   visually *look* like they're doing the right case-insensitive thing — `.toLowerCase()`
   appears right there on the left-hand side. The bug is that the right-hand side was never
   put through the same normalization; skimming the line doesn't catch it, only mentally (or
   literally) running the comparison does.
3. It is silent and non-crashing by construction, because of the `??` fallback: the loose
   branch always finds *something* (assuming any candidate matches the looser condition at
   all), so the function still returns a plausible-looking result. There is no error, no test
   failure signal, no empty-return to trip an obvious check — just a systematically
   less-precise choice than intended, forever.
4. The bug's real-world severity depends entirely on whether the fallback branch's looser
   match ever disagrees with what the exact-match branch would have picked. When there is only
   ever one candidate matching the loose condition (e.g. a browser that only exposes one `nl-*`
   voice), the two branches produce an identical result and the bug is completely unobservable
   in practice — until a second candidate appears (a browser/OS exposing both `nl-BE` and
   `nl-NL`), at which point the choice becomes whichever one the fallback's `find()` happens to
   hit first in array order, which is unspecified/environment-dependent.

## Concrete instance

`coachingplatform/frontend/src/lib/voorlezen.ts`'s `kiesStem()` (browser-TTS voice picker,
task 918, PR #75):

```ts
function kiesStem(taalPrefix: string, stemmen: SpeechSynthesisVoice[]) {
  const p = taalPrefix.toLowerCase();
  return (
    stemmen.find((s) => s.lang.toLowerCase() === `${p}-${p.toUpperCase()}`) ?? // dead: never lowercase
    stemmen.find((s) => s.lang.toLowerCase().startsWith(p)) ??
    undefined
  );
}
```

Fix: `` `${p}-${p}` `` (both halves of the region-tag guess are already lowercase, matching what
`.toLowerCase()` on the left side will always produce).

## Detection recipe for review

Whenever a diff contains a `.toLowerCase()`/`.toUpperCase()`-normalized equality check inside a
`??`/`||` fallback chain, do not just read it — evaluate it. Pick one concrete input, compute
both sides of the `===` by hand (or in a throwaway `node -e` one-liner), and confirm they can
actually be equal for *some* real input. If the right-hand side is built from a template literal
that re-derives a case-differing copy of the same variable (`.toUpperCase()`/`.toLowerCase()` on
one interpolated segment but not the whole literal), that is the tell — the two sides live in
different case spaces and can never collide.

## Why this is worth keeping

This codebase's own review protocol already lists ~70 named "CHECK" patterns for exactly this
kind of silently-wrong-but-never-crashing logic (SET-MEMBERSHIP-EXEMPTION,
RATIO-GRADIENT-LINEAR-INTERPOLATION, REFERRER-CLASSIFIER path-vs-host mismatch, etc.) — this is
the same family (a comparison whose two sides were never actually made comparable) but the
specific mechanical trigger (asymmetric case-normalization inside one interpolated template
literal) hadn't been named yet. Cheap to check (one manual evaluation), easy to miss on a skim
(both `.toLowerCase()` calls are visually present), and the failure mode (permanently dead
"preferred" branch, invisible until a second candidate appears) recurs anywhere code builds a
synthetic comparison target instead of normalizing the whole final string at once.

---
name: css-unicode-bidi-isolate-alone-does-not-fix-rtl-punctuation-3134
description: unicode-bidi:isolate on a Latin text node inside an RTL page does NOT fix trailing-punctuation bidi bugs unless paired with an explicit direction (or replaced with unicode-bidi:plaintext/a native <bdi>) — a merged, reviewed PR shipped this and it silently didn't work
metadata:
  type: project
---

a client Insights task 3134 (Arabic bidi punctuation bug, e.g. "a client
Certified Classic." rendering as "a client Certified" / ".Classic" — the
period jumping to the front of the Latin run). PR #1412 fixed it by adding
`unicode-bidi: isolate` to the relevant CSS classes (`.bdb-cat-hero__title
em`, breadcrumb spans, etc.) and got a CHANGES REQUESTED review approving
the CSS approach as "correct". It merged. **The bug was still live** on
the deployed Arabic test page after merge — confirmed by directly
screenshotting the deployed page, not by reading the diff.

Root cause: `unicode-bidi: isolate` creates an isolated bidi run, but that
run's *base direction* is still whatever the CSS `direction` property
resolves to — which, absent an explicit override, is **inherited** from
the ancestor (`rtl`, from `<html dir="rtl">` on an Arabic page). A trailing
neutral character (a period) at the edge of an embedded LTR run *within*
an RTL-based isolate still resolves against that inherited `rtl` base and
stays visually misplaced. `isolate` alone does not auto-detect direction
from content — only `unicode-bidi: plaintext` (or a native `<bdi>`
element, which behaves as `dir="auto"`) does that, via the UBA
first-strong-character heuristic, which is what's actually needed here.

Verified with a Chromium/Playwright fixture (`unicode-bidi: isolate` alone
→ still broken; `unicode-bidi: isolate; direction: ltr` → fixed; native
`<bdi>` → fixed; `unicode-bidi: plaintext` → fixed) and by swapping the
locally-edited CSS into a captured copy of the real live page's DOM and
screenshotting at both desktop and mobile breakpoints.

**Why this is a real review-process gap, not just a coding mistake**: the
review that approved PR #1412 read the CSS and pattern-matched it against
"industry knowledge that unicode-bidi:isolate is the fix for bidi
isolation issues" — which is only true when paired with an explicit
direction or when using plaintext/bdi. The code *looked* like a standard,
correct fix. Nothing in the test suite could catch this either — it's a
paint-time visual bug, not a DOM/logic bug, so `npm test`/`dotnet test`
green is not evidence a bidi fix actually works.

**How to apply**: any CSS-only fix for a bidi/RTL punctuation-placement bug
(a period, comma, or other neutral character landing on the wrong side of
an embedded LTR/RTL run) MUST be verified with an actual rendered
screenshot in the target locale, not just a code read — `unicode-bidi:
isolate` is a common but incomplete fix that reviews (including AI review
passes) will often approve without noticing the gap. Prefer
`unicode-bidi: plaintext` for RTL-context Latin fragments unless the
content can be BOTH Latin and RTL-native text in the same class (as
breadcrumbs can be) — `plaintext` auto-detects per-instance without
needing a "which content type is this" special case, and is a safe
uniform default because it also renders identically to a pre-existing
correct value on already-RTL text (verified: no change for pure-Arabic
content, no change for LTR-locale pages).

**Addendum (2026-09-11, task 3266, refinement session): the original PR's scope was too narrow, not just its CSS value.** PR #1412 only touched `.bdb-cat-hero__title em` and breadcrumb spans -- it never audited OTHER elements that render the same kind of content (Arabic-translated free text that can contain an untranslated Latin fragment) through a DIFFERENT template path. Task 3266 reported the identical symptom on `.bdb-cat-hero__desc` (the Type/Category page description paragraph, fed by `bi_get_type_content_translation()`/`bi_get_term_translation()` -- a separate whole-field-translation-with-English-fallback mechanism from the title/breadcrumb one). Zero `unicode-bidi`/`<bdi>` coverage exists anywhere else in the repo. **Generalized check for any future recurrence of this bug class**: when a bidi-isolation bug is reported again after a prior fix shipped for a DIFFERENT selector, don't assume the prior fix regressed -- grep the codebase for `unicode-bidi`/`<bdi>` coverage first; a second, sibling element rendering translated free-text content through its own separate code path is more likely than a regression of the first fix. Treat "does this fix's scope cover every element rendering this class of content" as its own refinement-stage question, the RTL-specific analog of the CSS-token-scope-audit pattern in `a client-insights-hairline-family-refinement-scope-audit-3216.md`.

**Addendum (2026-09-12, task 3266, review/merge session): PR #1471 shipped and deliberately deviated from this note's own `unicode-bidi: plaintext` recommendation.** `plaintext` (and `dir="auto"`/native `<bdi>`) resolve base direction from the FIRST STRONG CHARACTER only -- correct for the title/breadcrumb case here, but wrong for a translated Arabic sentence that happens to START with an untranslated Latin fragment (confirmed live on a deployed Arabic type page: `plaintext` flips that whole sentence to a left-aligned LTR paragraph). PR #1471 instead resolves direction from "does the text contain ANY RTL-script character at all" (explicit `dir="ltr"` only when it doesn't) -- this is the "explicit direction override" variant this note's own fixture already verified as working, just applied via the HTML `dir` attribute instead of a CSS `direction` property. Verified with real before/after/plaintext-alternative screenshots, not just a code read, per this note's own "how to apply" requirement. Separately, a repo-wide grep for the shared `.bdb-cat-hero__desc` CSS class surfaced 5 unrelated consumers (About/Bcc/Collection/Contact/Search pages) that do NOT need this fix, since none of them source content from the whole-field-translation-with-fallback mechanism that causes the bug -- see `a client-shared-css-class-not-shared-content-mechanism-3266.md` for why a shared CSS class is not itself evidence of shared exposure.

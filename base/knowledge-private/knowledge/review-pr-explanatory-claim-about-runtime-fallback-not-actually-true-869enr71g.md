# Review: a PR's own explanatory comment can misdescribe runtime behavior while still meeting the task's literal ask

**Task:** 869enr71g (STM plugin / simple-translation-manager, PR #35, "show default translation as placeholder for missing translations")
**Date:** 2026-08-23

## What happened

The implementer's PR description and `AGENT_PROGRESS.md` entry justified the feature with: "STM's runtime string lookup (see `functions.php::__stm()`) has nothing published for that language, so visitors effectively see whatever the default language's text is."

Tracing the actual runtime code (`functions.php::__stm()` → `Cache::get_translation()`) showed this is **not true**: `Cache::get_translation()` queries the DB strictly for the requested `$lang`, no default-language fallback at all. `__stm()` falls back to a caller-supplied `$fallback` string literal hardcoded per theme call site — which is *usually* the same text as the default-language DB translation (since themes are typically authored in the default language first), but is not sourced from it and is not guaranteed to match.

## Why this wasn't a blocker

The task's own literal wording was: *"I want to show the default translation as the placeholder."* That is exactly what the PR does — it shows the default LANGUAGE's own stored translation as the placeholder for a missing one. The task does not ask the placeholder to provably match live runtime visitor-facing output; it asks for the default translation, full stop. The PR's own comment overstated its justification ("what visitors currently see") but the shipped behavior matches the actual written acceptance criterion.

**Verdict: approved and merged**, with the mismatch noted as a documentation-accuracy nit, not a functional gap. No code change was needed.

## Generalizable check

Before treating a PR's own explanatory framing of "why this is correct/valuable" as ground truth, trace the cited runtime code path — the review protocol already has many checks in this shape (PRIOR-VERIFICATION-CLAIM'S OWN GROUND TRUTH NEVER RE-DERIVED, DOD-ASSERTS-PRE-EXISTING-PROTECTION, etc.). This is a narrow addition to that family: when the *only* consequence of the false claim is that the PR's own commentary is imprecise, but the actual acceptance criterion is still met by the literal code — grade the code against the letter of the task, not against the implementer's own possibly-inflated rationale for it. Don't inherit a "this proves what visitors see" framing without grepping the actual lookup chain when the task explicitly asks for something narrower and structurally simpler (here: "the default translation," not "guaranteed-accurate visitor-facing fallback text").

## Related

- [[stm-fakewpdb-cannot-parse-aliased-subquery-sql]] — test-infrastructure gap in the same repo, found while this feature was built
- The plugin's per-post Translations meta box (`templates/meta-box-translations.php`) is a structurally different data model (title/slug/excerpt/content fields, not the `stm_strings`/`stm_translations` table pair) with no equivalent placeholder — noted as a follow-up scope, not filed as its own task since the current task's literal scope ("Translation Strings" screen) doesn't name it.

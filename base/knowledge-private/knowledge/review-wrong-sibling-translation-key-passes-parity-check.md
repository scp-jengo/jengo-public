---
title: i18n review — a wrong-but-existing translation key passes both missing-key and EN/NL-parity checks
source: task 869edurvn, PR #640 (seo-god, dashboard language switcher)
type: pattern
date_integrated: 2026-08-05
tags: [i18n, react-i18next, code-review, translation-keys, seo-god]
relevance_to_jengo: first-of-its-kind translation-key bug class for i18n review tasks — the two obvious automated checks (missing key, EN/NL key parity) both structurally cannot catch it
---

# i18n review — a wrong-but-existing translation key passes both missing-key and EN/NL-parity checks

## Core Claim

When reviewing a PR that migrates hardcoded strings to `t('namespace.key')` calls, there are at
least three independent failure modes, and the two easiest to check automatically only catch two
of them:

1. **Missing key** (used in code, absent from the locale JSON) — a runtime warning/fallback,
   catchable by grepping every `t('...')`/`Trans i18nKey="..."` call against the flattened key set
   of the locale file. Cheap, mechanical, worth doing on every i18n PR.
2. **EN/NL key parity gap** (a key exists in one locale file but not the other) — catchable by
   flattening both locale JSON files and diffing their key sets. Also cheap and mechanical.
3. **Wrong-but-existing key** (the developer reaches for a key that exists, resolves without error,
   and is present in both locales — but is semantically wrong for the call site it's used at). This
   passes BOTH of the checks above with 100% green, because the key isn't missing and it isn't
   parity-mismatched — it's just pointing at the wrong string. There is no automated check that can
   catch this without understanding what each string is *supposed* to say at its call site.

## Concrete Example

`SettingsPage.tsx`'s `handleDeleteAccount` catch handler was originally:
```ts
alert(error.response?.data?.message || 'Failed to delete account. Please try again.')
```
The PR translated it to:
```ts
alert(error.response?.data?.message || t('settingsPage.deleteModal.heading'))
```
`settingsPage.deleteModal.heading` is a real, correctly-translated key — it's just "Delete Account"
/ "Account verwijderen" (the modal's title), not an error message. The original English string
never got its own key at all. Result: a failed delete-account API call (with no server-provided
message) pops an alert box that just says "Delete Account" in either language — worse than the
pre-PR UX, and invisible to:
- `tsc`/`vite build` (compiles fine, valid key reference)
- the missing-key grep (key exists)
- the EN/NL parity diff (both locales have it)
- the PR's own test suite (61/61 passed — no test exercised this specific catch branch)
- CI (the whole repo's CI was independently broken that day for unrelated infra reasons, but even
  a green CI run would not have caught this — no test asserted the alert's content)

## Detection Method That Actually Caught It

Manual close-reading of the diff, file by file, string by string — specifically comparing each
`t('key')` call's ORIGINAL hardcoded English string (from the `-` line in the diff) against what
that same key's value actually reads in the new locale JSON (from the `+` lines). The mismatch
(original said "Failed to delete account...", the referenced key's actual value says "Delete
Account") is only visible when you hold both texts side by side per call site — not when checking
key existence in isolation.

**A cheaper systematic version for future i18n reviews:** for every changed line of the form
`- 'literal string'` / `+ t('some.key')`, pull `some.key`'s value from the new locale JSON and
diff it (case-insensitively, ignoring trivial punctuation) against the original literal. An exact
or near-exact match is fine; a real semantic mismatch is the tell. This is scriptable (parse the
unified diff, pair up `-`/`+` line clusters per hunk, resolve each `t()` key against the JSON) and
would have caught this specific bug without needing a human to read all ~260 keys by eye.

## Implications for Jengo

- On any i18n/translation PR review: missing-key + EN/NL-parity checks are necessary but NOT
  sufficient. Add a third pass — pair each replaced literal string with its new key's actual
  resolved value and confirm they mean the same thing.
- This is a genuinely different failure shape than the previously-documented i18n patterns in this
  knowledge base (which are about missing translations, mixed-language pages, or untranslated
  strings) — worth watching for repetition before it graduates into a formal named review check in
  `jengo-agi`'s `BuildReviewTaskPrompt` (per Kaizen: don't codify a protocol addition from a single
  observation).
- The bug was small and mechanical to fix in-session (add the missing key, fix the reference) —
  consistent with existing precedent of fixing narrow, well-understood review findings directly
  rather than bouncing the whole PR back to `todo` for a one-line fix.

## Connections to Existing Knowledge

- Distinct from `knowledge/review-verify-new-test-file-builds-and-nullable-sql-param-type.md` (a
  different "green build/tests don't prove X" class, there about cross-project package version
  skew, here about translation-key semantics).
- Same root pattern-family as the various "shared field reused for a new purpose without
  re-verifying coverage" checks (e.g.
  `knowledge/a client-platform-scalar-snapshot-third-recurrence-datastatus.md`) — in both cases, an
  existing, valid-looking artifact (a snapshot field / a translation key) is reused at a new call
  site without checking whether it actually fits that new context.

## Actionable Takeaway

When reviewing an i18n migration PR, do the missing-key and EN/NL-parity checks (cheap, mechanical,
always do them), but do not stop there — spot-check (or better, script) that each replaced
literal's meaning survived the move to its new key. Green build + green tests + perfect key parity
is not proof the translated strings are the *right* strings.

---
title: i18n review anti-patterns — when t() coverage passes grep but breaks non-English
source: Code review of PR #926 (client-manager) for ClickUp task 869cef7h1
type: pattern
date_integrated: 2026-04-18
tags: [i18n, i18next, code-review, react, localization, anti-pattern]
relevance_to_jengo: When reviewing i18n coverage PRs, English-only bugs slip past unless the reviewer explicitly checks non-English grammar behaviors. A PR can replace every hardcoded string with t() and still be broken for German, Dutch, French, Spanish.
---

# i18n review anti-patterns

## Core Claims

1. "No hardcoded English strings remain" is necessary but not sufficient for i18n coverage. Four specific anti-patterns can pass that check while producing ungrammatical output in non-English locales.
2. Grep-style reviews ("every user-visible string is wrapped in `t()`") are blind to how the *values* in interpolation variables are constructed — the bug lives in the caller, not the key.
3. Locale JSON files can be silently extended with keys nobody consumes. Pure addition doesn't break builds; only consumer refactors close the loop.

## Anti-patterns (with real examples from PR #926)

### AP-1: The `{{plural}}` sidecar variable

```tsx
const plural = count > 1 ? 's' : '';
t('social.bulkActions.deleted', { count, plural });
// en: "{{count}} post{{plural}} deleted"        → "2 posts deleted"  ✅
// de: "{{count}} Beitrag{{plural}} gelöscht"    → "2 Beitrags..."    ❌  (should be Beiträge)
// nl: "{{count}} bericht{{plural}} verwijderd"  → "2 berichts..."    ❌  (should be berichten)
// fr: "{{count}} publication{{plural}} supprimée(s)" → doubled-up s ❌
```

The fix is i18next's built-in plural suffixes (`key_one`, `key_other`, ...), which let each locale express its own plural forms including the zero/few/many rules some Slavic/Celtic languages need. Never pass `'s'` as a data value.

### AP-2: Concatenated translated tokens

```tsx
{showSubPosts ? t('social.hideSubPosts') : t('social.showSubPosts')} {t('social.subPosts')}
// en: "Hide Sub-Posts"       ✅
// de: "Ausblenden Unterbeiträge"  ❌  (German expects noun-then-verb: "Unterbeiträge ausblenden")
```

Word order is a grammatical property of the target language. Concatenating two translated tokens in a fixed order locks English SVO onto every locale. The fix: compose a single phrase per variant (`hideSubPosts: "Sub-Posts ausblenden"`), or use a full sentence key with one interpolation slot.

### AP-3: Dead translation keys — keys without consumers

The PR added full `social.inbox.*` and `social.integrations.*` trees (~30 keys × 5 locales = 150 entries). Neither `SocialInbox.tsx` nor `IntegrationsPage.tsx` was modified; grep finds zero references to the new keys. The JSON grew, but the UI didn't change.

This bloats the bundle, misleads future translators ("why is this key unused — is my component stale?"), and creates the false impression that those screens are covered. Review check: for every new leaf key, grep the .tsx tree for a reference.

### AP-4: Scope-bundled unrelated changes

PR #926 flipped the Vite dev port `5173 → 5213` and added `strictPort: true` across `vite.config.ts`, two READMEs, and `start-dev.ps1` — unrelated to i18n, invalidates existing Google OAuth authorized origins, and spreads blast radius across every developer's local env. Not an i18n bug, but the i18n review catches it because one PR = one concern.

## Review checklist for i18n PRs

When reviewing a PR titled "i18n coverage" or similar:

1. **Scope audit**: does any file outside `src/i18n/` or the components in the task spec change for non-i18n reasons? Flag scope creep.
2. **Plural audit**: search the diff for `? 's' : ''` or any JS-side plural string construction. If present, verify the locale values aren't using it directly — they should use i18next plural suffixes.
3. **Concatenation audit**: search the diff for `{t('...')} {t('...')}` (two adjacent t-calls on one line). Each is a word-order trap in some target locale.
4. **Consumer audit**: for every new leaf key added to locale files, `grep -r 'new.key.path' src/` must return at least one .tsx/.ts hit.
5. **Interpolation audit**: template strings like `` `Failed: ${msg}` `` that got changed to `` `${t('social.failed')}: ${msg}` `` still concatenate outside i18next — better is a single key `t('social.failedWithReason', { reason: msg })` that lets the locale decide punctuation and order.
6. **Platform-name guard** (per task spec): Facebook, TikTok, WordPress, etc. must NOT be wrapped in `t()`.

## Implications for Jengo

- Reviewer agents should apply the above checklist on any PR that claims i18n coverage. Merely verifying "t() wraps the string" is a false positive filter.
- Implementer agents producing i18n PRs should be prompted to use i18next plural suffixes from the start — the `{{plural}}` sidecar is a natural-looking but wrong solution an LLM will reach for without the correct prior.
- Dead-key detection could be a lint rule (`i18next-parser --fail-on-unused`), which is a higher-leverage intervention than case-by-case review.

## Connections to Existing Knowledge

- `squash-merge-commit-bundling.md` — same anti-pattern family: one PR should carry one concern. Port changes hidden inside an i18n PR is the scope-creep variant.
- `list-detail-fallback-asymmetry.md` — similar "coverage looks complete until you flip the locale / hit the other code path" shape.

## Actionable Takeaways

1. Add this checklist to the review prompt template for any task tagged `i18n` / `multilanguage`.
2. When drafting an i18n implementation task, include explicit guidance: "Use i18next plural suffixes (`key_one`/`key_other`); do not pass a `'s'/''` variable."
3. Consider adding `i18next-parser` as a CI lint step in client-manager to fail PRs that add unused keys.

---
title: i18n verification must check service/hook layers, not just component JSX — hardcoded strings hide where useTranslation() isn't even reachable
source: task 869eckn5h round 2 (a client Insights a client-platform, PR #797)
type: pattern
date_integrated: 2026-08-01
tags: [a client-insights, i18n, react, code-review, verification, hooks, services]
relevance_to_jengo: extends the existing i18n-review-antipatterns.md checklist with a check that catches a bug class the checklist's "grep the diff for t()" approach structurally cannot see
---

# i18n verification must check service/hook layers, not just component JSX

## Core Claims

1. A component-level "every string goes through `t()`" audit (grepping `AgentPanel.jsx`, `Chat.jsx`, etc. for bare JSX text / `title=`/`aria-label=`/`placeholder=` literals) can report **zero hardcoded English** and still be wrong, because some of the strings the component renders are **not authored in the component at all** — they're returned by a plain JS module (a `services/*.js` file) or a custom hook (`hooks/use*.js`), neither of which has access to React context (`useTranslation()`) the way a component does.
2. Confirmed concretely on `a client-platform` task 869eckn5h: `AGENT_TOOLS` in `services/agentChat.js` (a plain exported object, `{ label: 'Fetch vehicle data', ... }`) supplied the tool-name text rendered in `AgentPanel.jsx`'s timeline/tool-calls-tab/run-list and `ChatMessage.jsx`'s `ToolBlock` — 3 different render sites, all faithfully rendering `meta.label` with zero further transformation, but the *string itself* was born hardcoded-English one file removed from any of them. A prior session's own component-level verification (thorough — checked headings, buttons, placeholders, dialogs, quick-task label AND prompt text) missed this because it never looked outside the 8 page/component files the task named.
3. Same shape for `hooks/useVoiceControl.js`: `setError('Microphone access denied — ...')` is a plain `useState` setter call inside a custom hook with no `t()` in scope; the *consuming* component (`ChatComposer.jsx`) does have `t()` but was rendering `{voiceState.error}` verbatim, not through any translation call, so a grep for `title=`/`aria-label=`/bare-JSX-English in `ChatComposer.jsx` itself finds nothing — the hardcoded string lives in the hook, not the render.

## Key Concepts

- **Indirection breaks JSX-only greps.** Any audit method that only reads component render trees (JSX text nodes, `title=`/`aria-label=`/`placeholder=` attributes, `alert()` calls) is blind to a string that arrives at the component pre-built from elsewhere — a service constant, a hook's derived state, a mapped/lookup table (`STATUS_LABELS[status]`, `TOOL_META[name].label`), a validation-error message thrown deep in a fetch wrapper.
- **The fix pattern, not just the audit pattern**: since hooks/services can't call `useTranslation()` (no React context), the correct fix is for them to return a *key* (`labelKey: 'agents.toolNames.fetchVehicleData'`, or `{ key: 'chat.voiceErrorMicDenied', params: {...} }`) and let the consuming component resolve it via `t()` at render time — never try to inject `t` into the service/hook itself (would require prop-drilling `t` through every call site, or duplicating the whole translation table inside the hook).

## Implications for Jengo

- When implementing OR reviewing an i18n task, after the component-level audit passes clean, do one more pass: grep every `import { ... } from '../services/*'` and `import { use* } from '../hooks/*'` referenced by the target components, then check each imported constant/function for embedded English literals that flow into rendered output (`.label`, `.name`, `setError('...')`, thrown `Error('...')` messages that get displayed, not just logged).
- This is a distinct check from `i18n-review-antipatterns.md`'s AP-1–AP-4 (which assume the string is already correctly routed through `t()` and check the *grammar/plural/word-order* of the translation) — this check is upstream of that: "is this string even reaching a `t()` call at all," for strings that never appear as JSX text in the first place.
- A useful verification agent instruction: "list every distinct visible string the page renders, then for each one, trace it to its literal source — if that source is not a `t('key')` call, flag it, regardless of which file the literal sits in."

## Connections to Existing Knowledge

- `knowledge/i18n-review-antipatterns.md` — the existing i18n-PR review checklist; this doc adds a "where do hardcoded strings hide" check that precedes AP-1–AP-4's "is the translation grammatically correct" checks.
- `knowledge/a client-manager-app-page-never-wired-to-i18n-despite-prebuilt-keys.md` — same task (869eckn5h), the refinement-stage finding about the wiring gap between existing keys and components. This doc is the round-2 finding: even after the wiring gap is closed and every named component is grepped clean, service/hook-layer strings can still slip through.

## Actionable Takeaways

1. Add a service/hook sweep as a standard step in any i18n verification: `grep -rn "label:\|setError(['\"]" src/services/*.js src/hooks/use*.js` (adjust patterns per codebase) for the files actually imported by the target components, not the whole repo.
2. When a hook or service needs to surface a user-facing message, have it return a translation key (+ optional interpolation params), never a literal string — the consuming component resolves it via `t(key, params)`.
3. Treat "zero hardcoded English in the 8 named files" as necessary but not sufficient — the true completion bar is "every string reaching the DOM traces back to a `t()` call," which requires following imports one level out, not just grepping the files the task description named.

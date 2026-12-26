---
name: jengo-live-meeting-3887-heading-translation-not-content-language-fix
description: PR #86 translated saved-transcript section headings but left the actual live-summary extraction system prompt hardcoded in Dutch with zero language parameter
metadata:
  type: project
---

Task 3887 ("Match live summary and key decisions to detected meeting language") asked for
the LLM-generated summary/decision/action-item TEXT to follow the meeting's detected
language. PR #86 (same commit reviewed for [[jengo-live-meeting-4355-toast-not-persistent-pending-only-proposals-query]])
instead only changed `lib/live-summary.js`'s `toMarkdown()`/`parseMarkdown()` to emit/read
`## Summary`/`### Decisions` vs `## Samenvatting`/`### Besluiten` — these are the STATIC
markdown headings written around the saved transcript's summary block, not the content
itself.

**Root cause left untouched:** `server.js:2509` (`LIVE_SUMMARY_SYSTEM_PROMPT`, PR HEAD
b4764e7) is one static, fully-Dutch-worded prompt string with no language parameter,
passed unchanged into the `maybeRunLiveSummary` OpenAI call at `server.js:2590`. It does
contain an ambient instruction ("in de taal die in het gesprek overheerst" — "in the
language that dominates the conversation") but that instruction is itself written in
Dutch and buried inside a long Dutch system prompt — exactly the shape known to bias an
LLM toward the prompt's own language regardless of the instruction's content. The fix
never touches this function or this prompt at all.

**Established pattern that should have been reused:** the same file already threads
`liveMeetingLanguage(room)` into a SIBLING system-prompt builder at `server.js:2479`
(the `systemPrompt(...)` used by the transcription/task-suggestion agent) — proof this
repo already has the right primitive and convention; this PR's implementer just never
grepped for it.

**AC #4 (test coverage) also unmet:** `gh pr diff --name-only` on PR #86 shows zero test
files touched. The PR's own "all 41 unit tests pass" claim is the pre-existing suite
passing unchanged, not new coverage for language-matched extraction.

Detection method: whenever a task's bug report describes GENERATED CONTENT being in the
wrong language, and the fix only touches heading/label CONSTANTS or i18n-key selection
around a save/render path, trace the actual LLM call that produces the flagged content
(grep for the literal system-prompt constant/variable, not just files the PR touched) and
confirm it is parameterized by the detected language — a static prompt with an ambient
"write in the conversation's language" clause is not equivalent to an explicit,
per-request language directive, and reviewers should verify by reading the constant
itself, not by trusting that "language" appears somewhere in the diff.

See also [[jengo-live-meeting-4355-toast-not-persistent-pending-only-proposals-query]] —
same PR #86, a different one of its four bundled tasks, same lesson: a bundled multi-task
PR needs each task's own AC independently re-verified against the actual code path, not
just against whichever file the PR's own commit message claims to have addressed.

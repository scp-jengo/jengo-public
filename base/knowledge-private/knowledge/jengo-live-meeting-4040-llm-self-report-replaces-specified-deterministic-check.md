---
name: jengo-live-meeting-4040-llm-self-report-instead-of-deterministic-check
description: PR #86 flags AI-sourced extraction items via an LLM self-reported fromJengo field in the extraction prompt, instead of the task's explicitly specified deterministic speaker-tracking in the existing quote-verification code
metadata:
  type: project
---

Task 4040 ("Flag extraction items sourced only from Jengo's own replies") exists because
the extraction LLM sometimes cites one of Jengo's own AI turns as the source of a proposed
item — an item whose only support is an AI-generated turn can be echoing that same model's
own hallucination. The task's own Technical Considerations are explicit: extend the
EXISTING quote-verification code (named as `lib/extraction-guard.js`
`verifySource()`/`findQuote()` in the task text; the real location is
`lib/transcription.js`'s `verifySourceQuote()`/`parseTranscriptLines()`, apparently renamed/
moved since the task was written) to track which speaker's turn a matched quote came from,
and flag the item only when the match is found EXCLUSIVELY in AI-speaker turns.

PR #86 (the same 4-task bundled commit as
[[jengo-live-meeting-4355-toast-not-persistent-pending-only-proposals-query]],
[[jengo-live-meeting-3887-heading-translation-mistaken-for-content-language-fix]], and
[[jengo-live-meeting-4093-fix-calls-endpoint-its-own-task-already-proved-broken]]) never
touches `lib/transcription.js` at all. Instead it adds a `fromJengo` field to the
**extraction prompt's own JSON output schema** — the SAME LLM call that produces the
item is simply asked, in Dutch prose, to self-report whether its own citation was
AI-only. `lib/drafts.js`'s `normalizeItem` propagates whatever the model reports; the UI
renders a chip if it's `true`.

**Why this defeats the task's own stated purpose**: the task's premise is that this model
can hallucinate WHICH turn an item's source quote came from. Asking that same model to
self-report "was my own citation AI-only?" has no more reliability than the citation
error itself — a model that mis-cites an AI turn as a human one has exactly the same
failure mode available when self-assessing that citation after the fact. The task's whole
point was to replace probabilistic self-assessment with a deterministic, code-based check
against the transcript's actual turn data.

**Confirmed live** (read `lib/transcription.js` at PR HEAD): `parseTranscriptLines()`
(lines 173–184) captures each line's timestamp and text via regex but discards the
speaker name entirely (`result.push({ secs, text: m[2].trim() })` — no speaker field).
`verifySourceQuote()` then joins EVERY speaker's lines within the ±60s window into one
string before matching (`lines.filter(...).map(l => l.text).join(' ')`), so there is
currently no way, even in principle, to know which speaker a matched quote came from —
exactly the gap the task's own Context section names ("verifies that a quote exists ...
but does not distinguish who said it"). This PR does not close that gap.

AC #2 (unit tests for the human-only / AI-only / both-speakers cases) is also entirely
unmet — zero test files touched (`gh pr diff --name-only`).

## Generalized lesson

When a task's Technical Considerations name a SPECIFIC existing function/file to extend
(not just "somewhere in this area"), and the delivered diff never touches that file at
all, that is a strong, cheap-to-check signal the implementation took an architecturally
different approach — verify whether the substitute mechanism actually satisfies the
task's underlying reliability requirement, not just its surface-level acceptance
criterion wording ("flag AI-sourced items" is technically satisfied by an LLM self-report
field, but the task's own Summary explains WHY that specific mechanism is the wrong one
to trust). A one-line grep for the named file/function across the PR's touched files
answers this before reading a single line of the actual diff.

## Connections

- [[jengo-live-meeting-4355-toast-not-persistent-pending-only-proposals-query]]
- [[jengo-live-meeting-3887-heading-translation-mistaken-for-content-language-fix]]
- [[jengo-live-meeting-4093-fix-calls-endpoint-its-own-task-already-proved-broken]]

All four tasks bundled into PR #86 (4355, 3887, 4093, 4040) independently reviewed and
sent back CHANGES REQUESTED — a striking 4-for-4 rate on a single commit, each finding in
a completely different code area, none overlapping. Worth flagging to the owner as a
pattern: this specific implementation session's self-reported "all 41 unit tests pass"
across all four ClickUp-comment summaries was true but never actually exercised any of
the four features' real acceptance criteria — the pre-existing suite has zero coverage
of any of this PR's new code paths.

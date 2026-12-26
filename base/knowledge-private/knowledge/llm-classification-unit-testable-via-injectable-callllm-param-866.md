---
title: LLM-classification routing is unit-testable via an injectable callLLM parameter
source: JengoWork task 866 (jengo-live-meeting, meeting-board auto-routing)
type: pattern
date_integrated: 2026-08-29
tags: [testing, llm, dependency-injection, node.js, classification]
relevance_to_jengo: recurring shape — any task asking an LLM to classify/route input against a
  live, fetched list (boards, categories, tags) and specifying fixture-input-resolves-to-X unit
  tests, while the project's own test convention forbids real network calls in `node --test`/
  similar unit runs (e.g. "same runner as lib/X.js's tests", which are explicitly network-free)
---

# LLM-classification routing is unit-testable via an injectable callLLM parameter

## Core Claims

1. A task's own "How to test" section can name concrete input→output unit-test cases for an
   LLM-classification function ("notary meeting resolves to board X, standup resolves to board
   Y") while the project's established unit-test convention is explicitly network-free (no
   OpenAI/API calls in `node --test`, only pure logic).
2. These two constraints look contradictory — classifying a transcript's topic is intrinsically
   the LLM's job — but they resolve cleanly by splitting the routing function into two parts:
   pure logic (prompt building, response parsing, resolution against a supplied list, fallback)
   and one thin network call, then making that network call an **injectable parameter**
   (`callLLM(messages)`), not a hardcoded internal `openai.chat.completions.create(...)`.
3. Production wires the real OpenAI call at the actual call site (one small wrapper function in
   `server.js`); unit tests inject a **stub tied to the transcript's own content** (a regex over
   the prompt's transcript portion, not the appended list) so the two named fixtures ("notary
   text" → board 22, "standup text" → board 6) genuinely exercise the real prompt-building →
   parse → resolve pipeline, deterministically, in milliseconds, no API key needed.
4. A subtle trap in the stub itself: if the prompt template always appends the full candidate
   list (e.g. `"Beschikbare borden:\n- id 22: Notaris & Testamenten\n..."`), a naive keyword
   stub that regex-matches the WHOLE prompt string will spuriously match on the list's own board
   names (a "standup" fixture's prompt still contains the string "Notaris & Testamenten" because
   every board is always listed) — split the prompt on the list's own header string before
   matching, so the stub only inspects the actual transcript content.

## Key Concepts

- **Injectable LLM call boundary**: the one non-pure function in an otherwise-pure module,
  passed as a parameter with a default real implementation at the production call site, never
  imported/required directly inside the pure module.
- **Fixture-tied stub**: a fake `callLLM` that branches on the SAME transcript content a real
  LLM would key its classification on, so the fixture text itself (not a hardcoded return value)
  drives which board the test expects.
- **Prompt-list self-match trap**: any prompt template that lists all valid categories verbatim
  will make a whole-string keyword stub falsely match every fixture on every category name.

## Architecture / Mechanism

```
lib/board-routing.js (pure, unit-tested, no network):
  buildBoardClassificationMessages(transcript, context, boards) -> [{role,content}, ...]
  parseBoardClassification(rawJsonString) -> {boardId,reason} | {newBoard,reason} | null
  resolveTargetBoard(classification, boards, fallback) -> {boardId, boardName, reason, isNew}
  classifyMeetingBoard(transcript, context, boards, fallback, callLLM) ->
      awaits callLLM(messages), parses, resolves — never throws, always degrades to fallback

server.js (the one real network call):
  async function callBoardClassifier(messages) {
    const resp = await openai.chat.completions.create({... messages });
    return resp.choices[0]?.message?.content || '{}';
  }
  // production: classifyMeetingBoard(text, context, boards, fallback, callBoardClassifier)

test/board-routing.test.js (no network):
  function fakeClassifier(messages) {
    const transcriptPart = messages.find(m=>m.role==='user').content.split('Beschikbare borden:')[0];
    if (/notaris|testament/i.test(transcriptPart)) return Promise.resolve('{"boardId":"22",...}');
    ...
  }
  // classifyMeetingBoard(NOTARY_TRANSCRIPT, '', BOARDS, FALLBACK, fakeClassifier) -> boardId '22'
```

## Implications for Jengo

- When a task's DoD names concrete "input X resolves to output Y" test cases for any
  LLM-driven decision (routing, tagging, scoring, extraction-with-branching), check whether the
  project's existing unit-test convention is network-free before assuming a live-API test is
  required. If it is network-free, this injectable-callLLM split is the way to honor both the
  literal DoD wording and the existing no-network convention — do not silently drop the
  named-fixture tests as "impossible without a real LLM."
- This is a strictly better default than either (a) skipping the unit test and only doing a
  manual/live check, or (b) hardcoding a keyword-heuristic classifier in production just to make
  it unit-testable — the production code stays genuinely LLM-driven, and the tests still prove
  the plumbing (prompt shape, parse tolerance, fallback triggers) is correct.
- Still do a REAL live verification pass separately (real API key, real fetched list, real
  transcript) before shipping — the injected-stub unit tests prove the pipeline's shape, not
  that the real model actually classifies real transcripts correctly. On this task, a real
  GPT-4o-mini call against the live JengoWork board list correctly classified a real notary
  transcript to "Notaris & Testamenten," confirming the unit-test-proven plumbing produces the
  right real-world answer too.

## Connections to Existing Knowledge

- Complements the many `headless-verify-*` patterns in `CLAUDE.md` (stub the untestable
  boundary, keep the real call for one live pass) — this is the same principle applied to an
  LLM call specifically, rather than a DB/HTTP/browser boundary.
- Same "no fs/network in the pure module" discipline already established by
  `lib/drafts.js` in this exact repo (task 405/471) — this task extended that discipline to a
  module that fundamentally needs an LLM, rather than avoiding an LLM entirely.
- Live-verification method reused
  `jengo-knowledge-private/knowledge/iam-gated-node-app-live-verify-via-side-port-env-override.md`
  (task 471) — side-port instance, IAM gate off via env var — extended here with a
  "[TEST - safe to delete]" throwaway JengoWork BOARD (not just a throwaway task) for a
  feature that creates boards, avoiding pollution of a real production board (22).

## Actionable Takeaways

- When designing any LLM-classification/routing function going forward: default to the
  injectable-callLLM split from the start, even if no unit test is asked for yet — it costs
  nothing and keeps the option open.
- When writing a fixture-tied stub against a prompt template that echoes a candidate list
  verbatim, always scope the stub's content check to the portion before the list is appended.

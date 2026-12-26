---
title: Meeting-extraction accuracy (task 3430) - the model never saw the timestamps it was asked to cite, and how a deterministic guard layer fixed the rest
source: JengoWork task 3430, <github-org>/jengo-live-meeting PR #53 (meeting KTUE2P, 2026-09-14)
type: discovery
date_integrated: 2026-09-24
tags: [jengo-live-meeting, draft-extraction, whisper, hallucination, llm-guard, quote-verification, playwright, windows-host]
relevance_to_jengo: any pipeline that asks an LLM to cite evidence needs a code-side check that the evidence exists; prompt wording alone cannot enforce it
---

# Meeting-extraction accuracy (task 3430)

## Core Claims

1. **The extraction prompt asked the model to cite `source.time` from the `[HH:MM:SS] Speaker:` labels, but
   `drafts.stripTranscriptMarkdown()` removed those stamps before the model saw the text.** Every `source.time`
   the model ever produced was therefore a guess (or a copy of the prompt's own `10:42:05` example). The source
   field looked like traceability and was not. Fix: `parseTranscript()` keeps the stamps and
   `turnsToTimedText()` feeds them; the plain form stays for the board classifier.
2. **Whisper's Django-for-Jengo mishearing has three layers, and only the first was fixed in task 880:**
   address context ("hey Django"), product names (`DjangoWorks`, `Django Cloud Workspace`, `Django HCI/ACI/HAI`
   - AGI comes back as ACI/HAI/HCI), and every other bare mention. The bare-mention layer must be
   "replace unless the surrounding sentences are about the framework" (closed keyword list, +-1 sentence
   window), because this is a Jengo tool where the reverse default is far more often right. `Django-<word>`
   compounds are identifiers (django-admin, django-cors-headers) EXCEPT a short allowlist of plain Dutch/Jengo
   nouns (`Django-omgeving`) - the Jengo agent echoes the wrong name back in its own replies, and those replies
   are part of the transcript.
3. **Correcting only at transcription time is not enough.** Already-saved transcripts still hold the mishearing.
   Correct per turn in `parseTranscript(md, { correctText })`, which every extraction consumer reads through.
   Per turn, not per file: the address-context regexes are anchored to the start of a text.
4. **Prompt rules ("one item per ask", "cite verbatim") did not hold on their own; a deterministic post-check
   did.** Three real-LLM runs on KTUE2P: the model split the two-ask turn 0, 1 and 2 items depending on the run.
   `addMissingAskItems()` (imperative sentences, >=2 per human turn, "covered" = half of the ask's content words
   appear in some item's title/description/QUOTE) made the outcome the same every run. Including the quote in
   the coverage pool is what keeps a Dutch-titled item from causing an English duplicate.
5. **Quote verification design that worked:** exact normalized-token match, else ordered-token overlap (LCS)
   >=80% for quotes of >=5 tokens; only inside ONE turn or two neighbouring turns (a whole +-2 min window lets
   common words fake a fuzzy match); wrong timestamp but real quote = repair the time, never punish it; no
   match anywhere = `source.verified=false`. **Flag, never drop** - the review note is explicit that verification
   must not block filing. The real run flagged exactly the item whose quote was a Dutch *translation* of an
   English utterance, which is the right call (it is not verbatim).
6. **The proposals API does not read the drafts JSON, it reads the SQLite index.** A flag set in the store
   was invisible in the UI until a new nullable `extracted_item.source_verified` column was threaded through
   `upsertItems`/`pendingItems`/`/api/proposals`. Only a real-browser Playwright spec caught this - the unit
   tests and the stubbed-LLM integration test all passed. UI flags on this app need an e2e, not just unit tests.
7. **Hallucination filter:** exact-substring keyword lists cannot catch rephrasings. Anchor a pattern on the
   *verb* ("thanks-word ... voor/for ... kijken/luisteren/watching/listening") within one sentence, so
   "bedankt voor de uitleg" and "thanks for your time" stay. JS gotcha: `\b` after a non-ASCII letter (`regard\u00e9`)
   never matches at end of string - drop the trailing `\b` on accented endings.

## Verification pattern worth reusing (real LLM, no live-data risk)

Run the real pipeline in a scratch dir: `JENGO_TRANSCRIPTS_DIR` + `JENGO_DB_PATH` under `C:/temp/<task>`, copy the
real transcript in, read the model API key from the service's env file inside the script (never print it), `require`
server.js (it only listens under `require.main`), call `generateDraftsForTranscript`. A few cents, no touch of the
live library or drafts store. Run it 2-3 times: model variance is the point.

## Host / tooling gotchas seen this session

- `playwright.config.js` `fs.rmSync(SCRATCH)` runs again in every worker while the webServer holds the DB -> `EPERM`
  on Windows (task 4038 territory). Workaround: an untracked copy that wipes once behind an env flag
  (`JENGO_E2E_WIPED_*`), plus a task-private `TEMP`. All 24 specs then pass. Delete the copy afterwards.
- `test/iam-only.test.js` red on Windows = libuv teardown assert with all asserts passing; confirm by running it in
  another develop worktree, not by re-reading it.
- The Bash tool rewrites `\uXXXX` escapes inside heredocs into raw characters and mangles backslashes inside
  Python string literals in heredocs. Write regexes/escapes with the **Edit tool**, and use `\p{M}` (not a
  combining-char literal) for diacritic folding.
- **A credential-lookup helper can print the secret in clear.** I ran one just to see the shape and put
  a CI-account token into this session's transcript. Always redirect to a file and pull the field out
  with a regex without echoing; never run it bare. (Flagged in the final summary; rotate if session
  logs are retained somewhere less trusted than this host.)

## Connections

- [[whisper-transcription-prompt-language-bias-869-task400]] - the vocabulary-hint half of the Django fix (task 880).
- [[jengo-live-meeting-windows-host-test-harness-quirks-and-fake-upstream-preload-3554]] - same host quirks.
- [[jengo-live-meeting-local-checkout-behind-origin-hides-recently-merged-files-3049]] - base clone was far behind; branch from origin/develop.
- Follow-up filed: JengoWork task 4040 (items whose only quote comes from Jengo's own AI replies).

## Actionable Takeaways

- When a prompt says "cite X from the input", grep that the input actually contains X in the form the prompt names.
- For any LLM-produced evidence field: build the deterministic verifier first, then decide flag vs drop with the user.
- A stubbed-LLM integration test proves the wiring, the real-LLM scratch run proves the behaviour, and a browser
  spec proves the user can see it - this task needed all three.

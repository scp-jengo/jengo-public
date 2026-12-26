---
title: jengo-live-meeting task-extraction quality audit (3430) - Django/Jengo name gap, item fusion, unverified source-quote citation, plus a live-vs-git drift trap
source: JengoWork task 3430, 2026-09-19 (backlog refinement)
type: pattern
date_integrated: 2026-09-19
tags: [jengo-live-meeting, whisper, task-extraction, refinement, git-drift, dev-server]
relevance_to_jengo: this repo's meeting-to-task pipeline directly feeds the owner's own backlog - a wrong extracted title/board silently degrades trust in the whole automation
---

# jengo-live-meeting: root-causing "the auto-extracted tasks are not accurate"

## Core Claims

1. the owner's vague complaint ("het moet juist zijn, nu is het niet juist", meeting KTUE2P,
   2026-09-14) was resolvable to concrete, reproducible bugs by reading the ACTUAL transcript
   + `.drafts.json` for the meeting he referenced (`C:\meeting\transcripts\meeting-KTUE2P-2026-09-14.md`
   on the dev server), not by speculating from the code alone. A vague "make extraction better"
   backlog ticket does not require a needs-input round-trip if the referenced meeting/session
   is still on disk - read it before drafting anything.
2. `correctAgentName()` (`lib/transcription.js`, task 880) only rewrites Whisper's "Django" back
   to "Jengo" in direct-address contexts (greeting + vocative + start-of-sentence-address
   regexes). Every other grammatical mention - "de Django Cloud Workspace", "Django-omgeving",
   "Django codec", "Django ACI" - reaches the extraction LLM uncorrected, and the LLM faithfully
   reproduces the wrong name into task titles ("Debug Django Codec Issue", "Status Update on
   Django Cloud Workspace" - both confirmed in this meeting's real `.drafts.json`, both actually
   about Jengo; the real Django framework is never mentioned in the whole 2+ hour meeting). This
   is a strong, evidence-backed root cause for "wrong title" complaints on this pipeline.
3. Item fusion: one spoken turn containing two distinct actionable asks ("Add status change
   command gate to [Jengo] HCI for needs input. Add button to autofill missing effort.",
   21:32:43 in the same transcript) produced exactly ONE garbled, incomplete draft item and
   silently dropped the first ask. The extraction prompt has no instruction or example covering
   multi-ask turns.
4. The current (already-deployed) extraction prompt asks the LLM for a `source: {time, quote}`
   citation on every item specifically to fight hallucination - but nothing server-side checks
   the quoted text actually appears in the transcript near that timestamp. It is a
   requested-but-unenforced anti-hallucination control, easy to close (fuzzy-match the quote
   against the transcript) and a much stronger defense than prompt wording alone.
5. `isHallucination()`'s keyword list is exact-substring, not fuzzy: "Veel dank voor het
   kijken!" (a real Whisper YouTube-style sign-off hallucination, confirmed present in this same
   transcript at 21:10:17) does NOT match the listed keyword `'bedankt voor het kijken'` because
   the wording differs by one word. Harmless in this instance (the extraction LLM didn't turn it
   into an action item), but a brittleness worth closing.

## Key Relations

- Separate, structural finding made while investigating: the LOCAL git clone at
  `<jengo-root>-live-meeting` was 60 commits behind `origin/master` (`git status --short
  --branch` showed `[behind 60]`) - this made an early diff against the live deployed
  `C:\meeting\server.js` look like a shocking 2x-the-code divergence (2059 vs 4177 lines) that
  first read as "production is running unreviewed, untracked code." Fetching `origin/master`
  fresh (needed a fresh CI-account token, since
  the token embedded in this clone's remote URL was expired/revoked) showed origin/master's
  `server.js` is 4021 lines - almost the same as live. The real, much smaller finding: production
  (`C:\meeting`) is a modest ~150 lines ahead of `origin/master` (an API-keys feature per task
  3441, plus `meetingTitle` auto-titling) - ordinary deploy-ahead-of-merge, not a red flag.
- This is a NEW instance of a recurring class already in memory:
  [[jengo-live-meeting-branch-reconciliation-3290-live-server-verify]] documented "verify an
  ops-snapshot branch against the live filesystem, not just git" for config/ops files. This
  instance extends the same caution to APPLICATION SOURCE itself: a stale local clone's own
  git-behind-ness can manufacture a false "prod is untracked" alarm. The fix is the same
  in both cases - fetch a fresh remote ref before trusting a local-clone diff for anything.
- [[gh-cli-classic-pat-missing-read-org-breaks-pr-edit-view]] and
  [[jengo-live-meeting-branch-reconciliation-3747-supersede-misdirected-fix]] cover the same CI-account token; this session re-confirms it works for a plain
  `git fetch` over HTTPS Basic auth when a clone's embedded remote URL token has expired.

## Implications for Jengo

- For ANY "quality is bad" complaint that names a specific meeting/session/run, locate that
  exact artifact on disk (transcripts, logs, `.drafts.json`-style side files) before writing a
  generic investigate-and-improve spec. The artifact usually contains the literal reproduction
  case for free.
- Before diffing a local git clone against a live deployed copy of the same app to argue
  "production has diverged from git," always check `git status --short --branch` for
  `[behind N]` first, and fetch a fresh ref if so. A stale local HEAD makes an entirely normal
  deploy look like a governance failure.
- A prompt-only anti-hallucination instruction ("don't invent a citation") is not the same as an
  enforced one. Wherever a codebase already asks an LLM to self-report a verifiable citation
  (a quote, a timestamp, a source id), check whether anything downstream actually verifies it -
  if not, that gap is usually cheap to close and meaningfully hardens the pipeline.

## Actionable Takeaways

- Task 3430 refined with a concrete four-item Done-when list keyed to this transcript's real
  turns, value=8, effort=8 (revised up from a prior session's unexplained value=8/effort=5/
  intent_confidence=6 that never posted a rationale comment or advanced past backlog).
- Whenever investigating this repo again, remember: `<jengo-root>-live-meeting` (git
  source) can be stale, `C:\meeting` (dev-server live deploy) is closer to ground truth for
  "what actually generated this output," and `origin/master` fetched fresh is ground truth for
  "what's actually reviewed and mergeable." All three can legitimately differ by a little; only
  a LARGE unexplained gap between live and freshly-fetched origin is worth flagging.

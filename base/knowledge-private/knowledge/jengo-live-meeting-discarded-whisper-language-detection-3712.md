---
name: jengo-live-meeting-discarded-whisper-language-detection-3712
description: jengo-live-meeting already detects each transcript chunk's spoken language via Whisper, but throws it away before summary/decision/action-item generation, which is hardcoded in Dutch
metadata:
  type: project
---

Task 3712 (JengoWork board 6) was filed as "AI output must use the conversation language, not the UI language" — but `jengo-live-meeting` has no UI-language setting at all. `public/index.html` and every OpenAI system prompt are simply hand-authored in Dutch (`html lang="nl"`, `toLocaleTimeString('nl-NL', ...)`, `DRAFT_EXTRACTION_SYSTEM_PROMPT`).

The real, verifiable gap: Whisper's `verbose_json` response already returns a per-chunk `language` field (`server.js:392-403`, normalized at `server.js:317-321`), broadcast to the client as a `.lang-tag` badge and used server-side only for hallucination filtering. It is never persisted into the chunk store — `embedAndStore()` (`server.js:592-602`) and `formatChunks()` (`server.js:630-634`) only keep `{id, text, embedding, ts}`. By the time `generateDraftItems()` (action/agenda items, `server.js:1306-1355`) or `summarizeDecisions()` (`server.js:1738-1761`) run, the detected spoken language is already gone, so the hardcoded-Dutch system prompt is the only thing left deciding output language.

**Why:** A backlog ticket's own framing of the mechanism ("UI language" vs. "conversation language") can be factually wrong about the codebase while still pointing at a real bug — the fix here is not "make output follow a UI toggle" (none exists) but "stop discarding a signal the app already computes."

**How to apply:** When a ticket contrasts two settings/toggles by name, verify both actually exist as distinct settings before drafting Done-when around that framing — grep for i18n/locale infrastructure the same way you'd verify a cited file/function exists. If only one side is real, rewrite the Problem statement around what's actually true (here: hardcoded Dutch vs. an already-detected-but-discarded language), not the ticket's original (inaccurate) framing. This is a case where writing an accurate spec required correcting the premise, not just filling in Done-when checkboxes around it — still didn't need `needs input`, since the corrected technical direction was unambiguous from the code alone.

See [[jengo-live-meeting-branch-reconciliation-3747-supersede-misdirected-fix]] for the sibling pattern of a task naming the wrong mechanism on this same repo.

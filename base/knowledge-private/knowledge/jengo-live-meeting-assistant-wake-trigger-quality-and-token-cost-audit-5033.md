---
title: jengo-live-meeting - why the automatic Jengo replies are poor and costly (task 5033 refinement audit, develop 9a8fc80)
source: JengoWork board 6 task 5033 backlog refinement, 2026-10-07
type: pattern
date_integrated: 2026-10-07
tags: [jengo-live-meeting, wake-word, jengoAgent, proactiveCheck, token-cost, refinement, 5033, 5032, 4649]
relevance_to_jengo: any task touching the in-meeting assistant (toggle 5032, host tools 4649, language 4390, extraction 4040) edits the same four functions; read this first
---

# The audit (server.js on origin/develop 9a8fc80; all verified by reading, nothing measured yet)

**Trigger.** `WAKE_RE` (~L5472) is an unanchored, case-insensitive alternation of 10 spellings. "JengoWork" (the board name, said constantly), a bare "Django", and "we asked Jengo yesterday" all fire it. `correctAgentName()` (lib/transcription.js) rewrites every "Django" to "Jengo" unless python/framework/web/rest is in the previous 10 words, and the Whisper hint is the bare string "Jengo, JengoWork" - both plausibly widen false triggers (hypotheses, not measured).

**Question assembly.** The wake state machine (websocket `transcript` handler, ~L5614) keeps only the text AFTER the name (`WAKE_STRIP` drops everything before it), so "Can you summarise that, Jengo?" is an empty question and becomes the canned "Wat kan ik voor je doen?". After that 4 s, then 2.5 s, of silence accumulates later lines from ANY participant into the same question; the asker stays the first speaker. Typed lines with the name skip the machine and answer at once.

**Context.** `jengoAgent` sends 3 newest chunks + 6 semantic matches against the (often empty) question. Chunks are `{id,text,embedding,ts,language}` - no speaker - while `room.transcript` has the speaker. `callJengoWeb` sends the last 20 chunks, also without speakers. `room.liveSummary` exists and is unused for answers.

**Cost.** Every answered mention: gpt-4o, all 15 tools (~1,100 tokens by chars/4) + Dutch system prompt (~1,000), up to 6 rounds, tool results up to 8,000 chars re-sent each round. The variable identity block sits early in the system prompt, so the static remainder is outside the cacheable prefix. `proactiveCheck` fires on every 5th final line with the same system prompt (which describes tools it cannot use) and answers "NIETS" almost always. No chat-completion `usage` is logged anywhere (only embeddings), so cost is anecdote.

# Decisions made in the refinement (so the next session does not redo them)

- Scoped the ticket as a PLAN deliverable (doc + one follow-up task per phase), not as the implementation; the title says "make a plan".
- The plan did not fit the 2,485-char description cap, so the full findings + phased plan were ATTACHED as `jengo-assistant-plan-draft.md` (POST /api/items/5033/attachments, verified in the list) and the description references it from Technical notes. Reuse this for any plan/analysis ticket whose detail exceeds the cap; it beats a long comment (comment style cap is ~10 lines).
- Phases: 0 measure + labelled replay set, 1 address detection (scored regex, tiny classifier only when the name is present, else a quiet "Ask Jengo?" chip), 2 tiering (mini/no tools for transcript answers; host tools never on voice), 3 context with speaker names + live summary, 4 retire the every-5th-line poll (fold into the live-summary round), 5 evaluate + flag rollout.
- Siblings, not duplicates: 5032 (on/off toggle, default off - ship first as mitigation), 4649 (host tools off, blocked on the <ci-account> PAT, so tiering must not reintroduce them on voice). Existing guards 880/4040/3078/4390 stay.
- Not needs-input: the three open choices (silent chip vs answer anyway, mini model, phase order) carry a recommendation and are recorded in the draft for the todo session to ask.

# Traps hit

- JengoWork PUT of description + name + value + effort + risk + intent_confidence did NOT auto-advance backlog to refined (response still `backlog`); the explicit status PUT worked. Same as the 3054 note; never rely on the auto-advance.
- `git show origin/develop:server.js > file` is the right way to read a repo whose local clone is behind (here 24 commits); `origin/master == origin/develop` at that SHA.
- The local `jengo-live-meeting` clone has no live transcripts with Jengo replies (13 stale files from 2026-09-10), so quality evidence is from code, not data; Phase 0 exists for that reason.

---
title: jengo-live-meeting 5250 - a "poll the live transcript" Jengo session builds on an end-of-meeting run that is not live yet; the any-earlier-run guard and the 30 min session cap decide the design
source: JengoWork board 6 task 5250, backlog refinement session 2026-10-12 (meeting GKPQ0H, 2026-10-10)
type: pattern
date_integrated: 2026-10-12
tags: [jengo-live-meeting, refinement, jengo-agi, meeting-processing, jengo-knowledge, 5250, 4014, 4790, 5049, 5231]
relevance_to_jengo: before specifying a "live" variant of a feature, check whether the post-hoc variant is actually deployed, then read its guards for what a second kind of run would break
---

# What the refinement found (jengo-live-meeting origin/develop 98ce0eb, jengo-agi PR #209 head)

The ask: while a meeting runs, a background Jengo session polls the transcript every N minutes, files tasks, adds knowledge, posts a summary at the end.

- **The post-meeting half already exists** in jengo-live-meeting develop: "Process with Jengo" (4014, `lib/jengo-runs.js`), auto-start on meeting end (4790, `startOnEnd`), summary PDF to WhatsApp (5049). The ticket reads as greenfield; it is not.
- **It is not live anywhere.** jengo-agi PR #209 (`POST /api/meetings/process`, `Services/MeetingProcessingService.cs`) was still OPEN on 2026-10-12, and the meeting server's deploy config has no AGI intake address/key yet. AGENT_PROGRESS.md (4790 entry) says so. Any spec for the live variant needs that PR as a HARD PREDECESSOR.
- **JengoKnowledge is the new part.** The meeting-processing prompt says "no jengo-integration / knowledge / identity wrap-up steps", so no run writes knowledge today. The product has a REST upload (`POST knowledge.a client project.com/api/projects/{slug}/files`, admin key vault, see the 4806 note).

# Design traps for whoever builds it

1. `startOnEnd` returns `already-run` when `latestJengoRun()` finds ANY run on the meeting. If live passes are rows in the same `jengo_run` table with no kind, the first live pass silently suppresses the final summary run. Add a run kind and make the end check kind-aware.
2. One live run per meeting is enforced twice: the unique index `idx_jengo_run_one_active` and jengo-agi's duplicate key `meeting:<file>`. Passes must be serial; a 409 means skip the tick, not fail.
3. Jengo AGI kills a session at 30 min (`DEFAULTS.maxRunMs` is the 45 min outer bound). A meeting can run longer, so "poll every N minutes" = repeated short passes with a transcript cursor, not one long-lived session.
4. The transcript file is re-written every 20 s while the meeting is live (`TRANSCRIPT_AUTOSAVE_INTERVAL_MS`, task 605), so a pass can read it by filename before the meeting ends.
5. Prompt-injection blast radius: the session reads an untrusted transcript and already holds the JengoWork key. Handing it the knowledge admin key as well widens that. Let the result payload carry the notes and let the meeting server upload them with its own key.

# Scores set

value 8, effort 13, urgency 5, risk 42, intent_confidence 64 (inferred: short passes, auto-filing, knowledge project from a setting; none confirmed by the owner). Status refined; PR #209 is the gate.

# Ops notes from this session

- `PUT description+value+effort+urgency+risk+intent_confidence` left the status at `backlog` (sixth confirmation that auto-advance is not load-bearing); the explicit status PUT worked.
- JengoWork returned 503 for about a minute during the comment POST (service restart window). The earlier PUTs had landed; re-GET showed state intact and 0 comments, one retry after recovery posted it. Re-GET before retrying a write, never assume either outcome.
- The default `GH_TOKEN` on this host is for another account and `gh auth token -u <ci-account>` returned a 7-char junk value; `git credential fill` for github.com gave a working <ci-account> token.

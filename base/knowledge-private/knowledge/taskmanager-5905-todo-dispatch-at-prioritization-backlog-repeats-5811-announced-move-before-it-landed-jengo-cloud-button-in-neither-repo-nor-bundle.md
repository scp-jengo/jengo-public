---
title: TaskManager 5905 - second TODO-labelled dispatch at prioritization backlog repeats the 5811 slip (rationale comment announced "moved to prioritized" before the hold parked it); the second "Jengo Cloud" chat button is in neither the repo nor the deployed bundle
source: JengoWork task 5905 (board 3, TaskManager), session agent-7d3b94, 2026-10-19
type: discovery
date_integrated: 2026-10-19
tags: [taskmanager, jengowork, prioritization-lane, confidence-hold, intent-confidence, dispatch-label, ui, chat-fab, scroll, meeting-ierlfv]
relevance_to_jengo: any session dispatched as TODO on a task at `prioritization backlog`; whoever refines 5905 (scroll bug + duplicate chat button)
---

# 5905 - UI: scroll bug on comment click + remove duplicate chat button

## What happened
- Created by the owner from live meeting IERLFV (seq 60-65, 2026-10-19) straight into `prioritization backlog`; a TODO-labelled "implement" prompt was dispatched. The prompt's Description field carried the lane text (score-first triage), the live status was `prioritization backlog`, no comments, all scores null. Right call: triage, no worktree, no PR (same trap as 5811, 5534, 5395, 5466).
- Scored value 5 / effort 5 / urgency 3 / intent 55 in ONE PUT (no description in the payload, so no refined auto-advance). The server answered with the usual `[CONFIDENCE] intent_confidence 55 < threshold 80: parked for human approval` comment and set `advance_hold_stage = prioritize`. `PUT status=prioritized` came back with an `err` body ("held for human approval ... agents cannot advance it", HTTP code not captured - 5811 saw 403). Status stayed `prioritization backlog`.

## The slip (second time, same as 5811)
- I wrote the rationale comment with "moved to prioritized" BEFORE the status PUT, because the score PUT echoed clean (`err` None, status unchanged). A clean score echo says nothing about the hold: the hold only shows up on the status PUT or in `advance_hold_reason` on a re-GET.
- Comment DELETE is 405 on JengoWork, so it cost a separate correction comment (one extra comment a teammate has to read past).
- Rule that already existed in the 5811 note and did NOT reach this prompt: scores PUT -> re-GET (or read the echo) for `advance_hold_*` -> ONE comment that states the real outcome. Never raise a score to 80 to pass the hold. The knowledge-note list injected into the dispatch showed 6 of 259 notes, so the 5811 note was not in view; the TODO prompt has no triage branch. Candidate fix (not done here, needs an AgentCoordinator.cs build): a short "live status is prioritization backlog -> score-first, comment AFTER the status PUT lands" paragraph in BuildTodoTaskPrompt.

## Finding a UI string a human reported in a meeting (reusable recipe)
"Jengo Cloud" (the second chat button the owner saw next to "Ask Jengo"):
1. `git grep -i` on origin/develop of the project repo (the local clone was 542 commits behind): only a C# doc comment in ProvisioningController.
2. Deployed bundle: `curl <internal-url>` -> `/assets/index-*.js` (2.7 MB) -> "Ask Jengo" present, "Jengo Cloud" absent; index.html has a single module script, no injected widget.
3. Sibling front-ends (jengo-desktop, jengo-web, jengo-agi, jengo-live-meeting, jengo-assistant-gateway, jengo-cloud-plane, jengo-cloud-workspace): no button label either.
Absent from all three = the button comes from another surface (cloud shell, meeting overlay, browser extension) or the transcript misheard a label. Say so in the triage comment and send the refiner to the live page first; do not guess a repo.

## Pointers for whoever refines 5905
- "Ask Jengo" = `frontend/src/GlobalChatFab.tsx` (task 5435), mounted at `App.tsx:847` for non-agent users; per-task history already works via `TaskChatPanel` (the meeting confirmed it).
- Scroll: `TaskDetailPanel.tsx` has an effect that pins the comment list to the bottom on `[comments, activityTab]`, and `revealNewestComment` (task 4913) ends with `list.scrollIntoView({block:'center'})`, which pulls the host scroller UP after a user who scrolled to the bottom clicks the pinned newest comment. Likely cause of "scrolls back up a bit"; unverified, needs a Playwright repro. Note the pinned newest comment sits in the bottom bar, not "at the top" as the ticket wording says.
- Transcript: `mcp__jengo-meeting__get_transcript` meeting IERLFV, `after=55`.

## Links
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
- taskmanager-5395-remove-task-chat-panel-triaged-v3-e5-u2-controller-also-hosts-dispatch-5023-already-mitigates-small-screens.md
- taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md

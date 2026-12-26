---
title: Task 4790 - "Jengo Meet does not auto-create tasks after meetings" is a missing end-of-meeting trigger plus unset AGI env, not a jm_ key problem
source: JengoWork board 6, task 4790 refinement, 2026-10-02
type: pattern
date_integrated: 2026-10-02
tags: [jengo-live-meeting, refinement, process-with-jengo, 4014, api-key, deploy-gap]
relevance_to_jengo: a ticket that blames a credential often hides a missing trigger and an unconfigured deploy; check what the merged feature needs at runtime before accepting the diagnosis
---

- Ticket guessed the `jm_` key must reach the processing agent. Wrong layer: jm_ keys are read-only (MCP reads, see [[jengo-live-meeting-4457-agent-mcp-registered-user-scope-and-documented-path-never-existed]]); the Process-with-Jengo run (4014) writes back with its own single-use `jr_` token ([[jengo-live-meeting-process-with-jengo-button-needs-new-agi-session-endpoint-4014]]).
- Real gaps: (1) the run is button-only; `autoExtractOnEnd` (settings.json, true) only makes *proposals* that wait for manual accept; (2) the live deploy config had no AGI intake address/key yet, so the run cannot start; 4014 was marked done/testing with the live deploy still awaiting the owner's OK.
- Lesson: a merged feature is not a working feature until its runtime config exists on the live host; grep the deployed `.env` names against the `process.env.X` list in the code.
- Outcome: refined with the auto-start spec, HARD PREDECESSOR 4014 live; value 13 / effort 5 / intent 80 / risk 30.

---
title: Voice-cloning-style backlog ticket needs live-deploy verification and a physical-action needs-input gate
type: pattern
date_integrated: 2026-08-05
tags: [clickup-refinement, needs-input, human-only-actionable, live-deploy-verification, elevenlabs]
relevance_to_jengo: refinement sessions must not trust a ticket's "already connected, just needs a config value" framing without checking the ACTUAL deployed config; and a class of ticket (real audio/video/physical recording of a named person) is inherently non-agent-doable regardless of how small the remaining technical steps look
---

# Voice-cloning ticket: live-deploy verification + physical-action needs-input gate

## Core Claims

1. A backlog ticket's "Context" section describing current system state ("ElevenLabs is gekoppeld maar gebruikt de standaard-stem" — "ElevenLabs is connected but uses the default voice") was factually wrong when checked against the live deployed config, not just against the git-tracked source.
3. Recording a specific named person's voice, and creating a voice clone from it, are physical/business actions no agent can perform now or later — they require (a) an actual human recording session and (b) a paid ElevenLabs account/API key, neither of which existed in the vault or anywhere in the repo.
4. This is a DIFFERENT class of `needs input` gate than the existing "pick between two production-config approaches" pattern in `knowledge/todo-task-own-dod-requires-pre-implementation-human-goahead.md` — here the blocker is not a design decision an agent could make with guidance, it's an irreducibly physical/business action.

## Key Concepts

- **Live-deploy verification vs. git-tracked verification**: checking `git show origin/<branch>:<path>` only proves what's committed, not what's actually deployed. A merged PR can be live-deployed (as it was here — the base `appsettings.json` on the prod server matched `main`'s new `ElevenLabs` block) while still having empty/unset secret values that no code change will fix.
- **Irreducibly-physical needs-input gate**: a sub-class of human-only-actionable ticket where the blocking action (record a real person's voice, obtain a paid third-party account) can never become agent-doable, unlike a "confirm which of two approaches" gate that resolves the moment the owner answers a question.

## Architecture / Mechanism

The production-server MCP tool (`a production-server MCP tool`: `ReadFile`, `ListDirectory`, `PowerShell`, `Cmd`, `Git`) was available this session and let the refinement check the ACTUAL deployed `appsettings.json` directly, rather than assuming the git state is what's live. This is a capability CLAUDE.md's tools section doesn't currently document for refinement use — it's listed only as a debugging tool, not as part of the refinement Phase 2 toolkit.

## Implications for Jengo

- During refinement, when a ticket's Context section describes current runtime behavior ("X is connected but does Y"), and a production-server file-access MCP tool is available for that deployment target, use it to verify the live config file directly — don't take the ticket's framing at face value even if the underlying feature code is confirmed merged.
- When a ticket's remaining work is "record a specific named person's voice" (or any other physical capture of a specific individual) plus "obtain a paid third-party account/API key that isn't in the vault," write the Definition of Ready normally (so the small remaining technical tail — fill config, recycle app pool, test — is captured for whoever executes it) but ALWAYS route to `needs input`, not `refined`. This will hold on every future re-check too, not just this one — don't re-litigate it on the next dispatch.

## Connections to Existing Knowledge

- `knowledge/todo-task-own-dod-requires-pre-implementation-human-goahead.md` — sibling pattern for design-decision needs-input gates; this doc documents the physical-action sub-case.
- CLAUDE.md "Human-Only-Actionable Tasks" section — same disposition, applied one stage earlier (at refinement, not at TODO execution).

## Actionable Takeaways

- Added a new pitfall to `skills/clickup-refinement.md` Phase 2 encoding both halves of this (live-deploy verification + physical-action needs-input routing).
- When a production-server MCP tool is connected for a project's actual deploy target, treat it as a first-class Phase 2 verification tool, not just a debugging fallback.

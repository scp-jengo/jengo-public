---
title: Backlog ticket's own comment can report partial completion of its own scope, with zero status movement
source: JengoWork task 1025 (Sinema), 2026-08-30
type: pattern
date_integrated: 2026-08-30
tags: [clickup-refinement, jengowork, backlog, verification, sinema]
relevance_to_jengo: refinement session guards (AUTO-BLOCKED marker, LIVE-STATUS orderindex race) are both keyed on status/metadata drift. This pattern slips past both because nothing about the task's status ever moved — the signal is purely in comment content vs. Done-when content, which only Phase 1's "read all comments" step surfaces.
---

# Backlog ticket reports its own partial completion via a sibling-session comment, status never moves

## Core Claims
1. A task can sit at `backlog` (lowest orderindex) for its entire life while one of its comments — written by a different session working a *related* task — reports that part of *this* ticket's own scope is already done.
2. Neither the AUTO-BLOCKED hard-stop nor the LIVE-STATUS GUARD (orderindex-based) fire here, because both are metadata checks and nothing about this task's metadata ever changed.
3. Trusting the comment blindly (skip verification, rewrite scope around its claim) risks building a spec on an inaccurate premise if the comment's author misjudged what counted as "done" for a differently-scoped ticket.
4. Trusting nothing and re-issuing the full original scope wastes a future implementation cycle re-doing work that is verifiably already finished.
5. The correct move is a narrow, live re-verification of the SPECIFIC sub-claim (does the binary exist at the named path, does the code actually read the named config key), not a blanket accept/reject of the whole comment.

## Key Concepts
- **Comment-content signal vs. metadata signal**: existing refinement guards (AUTO-BLOCKED, LIVE-STATUS orderindex) all key off task metadata (status, orderindex, marker strings). This pattern is invisible to all of them — it only exists in the text of a comment, checked against the ticket's own Done-when items, which is why Phase 1 ("read ALL comments in chronological order") is the only checkpoint that catches it.
- **Sibling-task bleed-through**: the comment reporting partial completion was written for a *different* task (1017, deploying the Sinema backend) but happened to resolve part of *this* ticket's scope (ffmpeg provisioning) as a side effect, and the session author correctly cross-posted the relevant fact here.

## Key Relations
- Partial-completion comment + Done-when checklist → per-item verification, not whole-ticket accept/reject.
- Verified-true sub-claim → removed from Done-when entirely (not left as an unchecked box), cited in Technical notes with how it was confirmed.
- Unverified/false sub-claim → keep in Done-when unchanged, note the discrepancy in the refinement comment.

## Architecture / Mechanism
On task 1025 ("provision ffmpeg + analysis runtime on the render host"): the only comment (from task 1017/PR #2's session) said ffmpeg/ffprobe were already present via chocolatey and wired through `Render:FfmpegPath`/`Render:FfprobePath` config keys, with "Still open for this ticket: docs/DEPLOY.md + smoke-check script" — but said nothing about the Python side (faster-whisper, PySceneDetect), which was the OTHER half of the original ask. Live verification (`where ffmpeg`, `grep RenderService.cs`) confirmed the ffmpeg claim exactly; a separate check (`python -c "import faster_whisper"`) confirmed the Python side was genuinely still unprovisioned, and no `docs/DEPLOY.md` or smoke-check script existed yet. The refined ticket narrowed to just the Python side + docs + smoke script.

## Implications for Jengo
- Every backlog refinement must treat a comment's "X is already done" claim as a hypothesis to verify against the live system, not as ground truth — regardless of who or what filed it.
- A comment resolving *some* Done-when items does not mean the whole ticket is resolved; check each item independently.
- This host doubles as the "dev server" target most sinema ops tickets will reference , which makes direct filesystem/command verification cheap and preferable to trusting narrative.

## Connections to Existing Knowledge
- Distinct from pitfall #197 in `clickup-refinement.md` (a *different* ticket duplicates a recently-merged PR, found via `gh pr list --search`) — here it's the SAME ticket, and the signal is a comment, not a PR search.
- Distinct from the LOW-END BLIND SPOT branch (status collapsed to `backlog` after real progress) — here status never moved at all; the ticket was always at the floor.
- Related in spirit to pitfall #16-#37 family (deploy-drift/already-shipped reframing) but scoped to partial, not full, completion.

## Actionable Takeaways
- Added as pitfall #209 in `jengo-system-private/skills/clickup-refinement.md`.
- On any backlog ticket whose comment thread names concrete infrastructure facts (paths, config keys, service names), verify those facts directly before drafting Done-when — cheap when, as here, "the dev server" is this same host.

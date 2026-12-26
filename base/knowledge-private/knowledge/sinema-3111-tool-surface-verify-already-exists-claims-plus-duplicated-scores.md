---
name: sinema-3111-tool-surface-verify-already-exists-claims-plus-duplicated-scores
description: Refining a Sinema agent-tool-surface ticket split from docs/agent-sessions.md — a design doc's "X already exists in Jengo AGI" claim needs live-codebase verification, not doc-trust; also a 4th confirmed instance of stale duplicated score fields on a backlog task, this time as a verbatim triplet match with a sibling task.
metadata:
  type: project
---

Task 3111 ("Agent tool surface: shell, file edit, probe_media, publish, ask_user") is one of
the ~14 siblings split from `docs/agent-sessions.md` (see
[[sinema-design-doc-split-into-sibling-tasks-check-titles-before-scoping-3155]]). Two findings
worth keeping for whoever refines the remaining unrefined siblings (3113, 3115, 3116, 3151,
3152, 3153).

## Finding 1: "Jengo AGI already has X" is a claim to verify, not a scope boundary to trust blind

The doc's "Where the session runs" section states: "Jengo AGI already has shell, file and image
tools; Sinema contributes the project-aware ones (`list_assets`, `publish`, `request_generation`)
as API endpoints." Read literally this only tells you the *shell/file/image* split, leaving
`probe_media` and `ask_user` (both named in 3111's own title/description) unassigned to either
bucket.

Grepping `<jengo-root>-agi` for `ask_user`, `AskUser`, `probe_media`, `ProbeMedia`,
`ffprobe` returned **zero hits** anywhere outside the Sinema doc itself. That's the actual
answer: `shell`/file-edit need no new code anywhere because a dispatched session is a real
Claude Code CLI process (per 3179's own notes, `AgentCoordinator.cs` spawns it and resumes it
via `claude --resume`) — Bash/Read/Write/Edit are inherent to that CLI, not a custom tool jengo-
agi built. `probe_media` and `ask_user`, despite reading like they might already exist
somewhere ("already has... tools"), are genuinely new and belong to Sinema. An Explore-agent
codebase audit (not just re-reading the doc) found the concrete prior art to build them on:
`Ffmpeg.Probe` in `backend/Sinema.Api/Services/RenderService.cs` already runs
`ffprobe -print_format json` for `probe_media`; nothing precedented for `ask_user` beyond the
video-specific `PipelineService.awaiting-approval` status (task 3151), which needs its own
status rather than reuse.

**Takeaway:** when a split-ticket's design doc asserts a tool "already exists," grep the
actual target repo (here, `jengo-agi`) for the tool's own name before either re-scoping it out
of the ticket or re-building something that's already free. A doc sentence is a hypothesis, the
grep is the check.

## Finding 2: identical value/effort/intent_confidence triplet duplicated verbatim across two sibling tasks — stronger tell than mismatched-stage fields alone

3111 arrived at this refinement with `value=13, effort=8, intent_confidence=85` already set on
a still-`backlog` task with `implementation_confidence=3, review_confidence=2` also already set
— the same abandoned-refinement-pass signature documented in
[[sinema-3178-stale-score-fields-plus-3151-tracker-drift-confirmed]] (4th confirmed instance on
this board). What's new here: those exact three numbers (13/8/85) are **also** sitting,
unchanged, on sibling task 3109 (already `refined`, checked directly). That's not two sessions
independently landing on similar-sounding scores — it's the same triplet copied wholesale,
almost certainly from a single earlier pass that scored 3109 and then pasted the same numbers
across multiple sibling backlog tasks without doing per-task analysis. Re-derived independently
this session: value stayed 13 (3111 is a named hard predecessor of 3178, same criticality as
3109), effort dropped to 5 (most of 3111's work wraps existing services, unlike 3109's from-
scratch session/workspace/transcript model), intent_confidence dropped to 78.

**Takeaway:** on this board, don't just check whether score fields are stage-mismatched
(3178's check) — also diff a backlog task's value/effort/intent_confidence against its own
named sibling tickets. An exact match across unrelated tasks is strong evidence of a copy, not
independent scoring, even when the fields aren't stage-mismatched.

## Connections

- [[sinema-design-doc-split-into-sibling-tasks-check-titles-before-scoping-3155]]
- [[sinema-3178-stale-score-fields-plus-3151-tracker-drift-confirmed]]
- [[sinema-3109-stale-ticket-open-question-vs-resolved-design-doc]]

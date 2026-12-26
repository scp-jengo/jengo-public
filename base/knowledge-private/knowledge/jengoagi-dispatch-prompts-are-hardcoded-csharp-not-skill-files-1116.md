# jengo-agi dispatch prompts are hardcoded C# string methods, not skill files — check AgentCoordinator.cs before trusting a ticket's "skill" citation

**Task:** 1116 (JengoWork board 1, "Jengo AGI"), refinement session, 2026-08-31/09-01.

## The finding

Task 1116's own description named three integration points for a new event-log emitter: "the session wrap-up ritual, clickhub-coding-agent skill, and clickup-reviewer skill." None of those exist as skill markdown files anywhere in `jengo-system-private/skills/` — that directory has 24 files (`clickup-refinement.md`, `jengo-integration.md`, etc.) and no `clickhub-coding-agent.md` or `clickup-reviewer.md`. `jengo-system-private/agents/` (referenced in the orchestration identity block's "Additional Context" table) does not exist on disk at all.

The real substrate: `<jengo-root>-agi\Services\AgentCoordinator.cs` is a single ~7000-line C# file where every dispatch prompt (TODO/REVIEW/BACKLOG/WATCHDOG) is built as one giant interpolated string literal inside a dedicated method:
- `BuildTodoTaskPrompt` (~line 1460) — this IS the "clickhub-coding-agent" role in practice; it's what tells a dispatched Claude Code session how to implement a `todo` task.
- `BuildReviewTaskPrompt` (~line 2811) — this IS the "clickup-reviewer" role.
- `BuildBacklogTaskPrompt` (~line 6844) — the refiner role; this is literally the method that generated the prompt driving this very refinement session (confirmed by exact text match: "MANDATORY FINAL STEP — JENGO INTEGRATION + SYSTEM UPDATE", "Step A: RUN JENGO-INTEGRATION SKILL", etc. all appear verbatim in the dispatch).
- `BuildWatchdogPrompt` (~line 6005) — the guardian role.

Critically, the "session wrap-up ritual" (Steps A-H, jengo-integration + identity update + etc.) is NOT duplicated four times. It lives in exactly one shared method, `BuildSelfImprovementStep(WorkItem work)` (~line 6721), which every one of the four `Build*TaskPrompt` methods calls via `{BuildSelfImprovementStep(work)}` string interpolation. A single edit to that one method changes the wrap-up behavior for TODO, REVIEW, BACKLOG, and WATCHDOG dispatches simultaneously.

Separately, the ticket's own "Design:" line cited `jengo-knowledge-private/proposals/2026-08-event-log-knowledge-graph/DESIGN.md` — this file does not exist; the `proposals/` directory's only entry is `2026-07-client-outcome-pricing`.

## Why this matters

This is a new specific instance of the existing `clickup-refinement.md` pitfall #132 ("a ticket's Technical notes can cite a private-repo source file that was never actually created — verify before planning around it"), but the citation error here is a category wider than a missing doc: it's a wrong MENTAL MODEL of the system's own architecture, baked into how a human (or an earlier session) phrased the ticket. "Session skills" reads as if Jengo's runtime behavior is governed by markdown skill files the way an interactive Claude Code session's behavior is — but for jengo-agi's autonomous dispatch loop specifically, the entire behavior surface for TODO/REVIEW/BACKLOG/WATCHDOG is compiled C# string literals in one file, edited via `dotnet build` + a gated redeploy (Orchestration Deploy Rule), not markdown a session can pick up by name at runtime.

Any future task that says "add X to the coding-agent skill" / "reviewer skill" / "watchdog skill" for jengo-agi's own dispatch behavior should be read as "add X to the corresponding `Build*TaskPrompt` method in `AgentCoordinator.cs`," and any change there requires a rebuild + a the owner-approved redeploy before it takes effect for future dispatches — it does not affect the currently-running session.

## Reuse

Before drafting a refined spec (or implementing a `todo` task) that asks to change "how jengo-agi tells agents to do X," grep `AgentCoordinator.cs` for the relevant `Build*TaskPrompt` method and for `BuildSelfImprovementStep` before assuming a skill file needs editing or a cited private design doc exists. This generalizes beyond board 1 — any ticket describing jengo-agi's own dispatch/prompt behavior (see `jengowork-board1-mixes-jengoagi-meta-and-taskmanager-ui-tickets-task469.md`) should check this file first.

## Connections

- `clickup-refinement.md` pitfall #132 (nonexistent private-repo citation)
- `jengowork-board1-mixes-jengoagi-meta-and-taskmanager-ui-tickets-task469.md` (board 1 is a mixed jengo-agi/taskmanager inbox)
- Sibling tasks 1117 (rejected-experiments/gated self-modification), 1118 (nightly knowledge-graph projection), 1119 (dev-identity experience streams) all build on task 1116's schema — a future refiner of any of those should re-check this same file structure rather than re-deriving it.

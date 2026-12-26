# jengo-agi has no per-project context cache; both workers share one dispatch hook point

**Task:** 788 (JengoWork board 1, refinement session), 2026-08-26.

## Finding

jengo-agi (source at `<jengo-root>-agi`) dispatches every task — from both the ClickUp
worker (`ClickUpMonitor`) and the JengoWork worker (`JengoWorkMonitor`) — through exactly ONE
shared method: `AgentCoordinator.ExecuteClaudeCodeSessionAsync` (`Services/AgentCoordinator.cs:638-686`).
It branches by `work.Type` to one of four prompt builders:
`BuildTodoTaskPrompt` (:1400), `BuildReviewTaskPrompt` (:2666), `BuildWatchdogPrompt` (:5511),
`BuildBacklogTaskPrompt` (:6350). There is no duplicated dispatch logic between the two workers —
`OrchestrationService` builds a `WorkItem` (with `Source = "clickup"|"jengowork"`,
`AgentCoordinator.cs:6611-6617`) from either monitor and hands it to this one shared path.

**No per-project cache/profile mechanism exists today.** The only "cache" in `AgentCoordinator.cs`
is an unrelated task-cooldown/rate-limit cache (:39-425). Every dispatched session re-derives
stable per-project facts (repo path, GitHub org, board→repo mapping, vault key names) itself —
the prompt text literally instructs the agent to "check the board->repo mapping in your own
context/CLAUDE.md" (:1751-1753) rather than being told the answer directly.

**A natural hook point already exists and is populated at enqueue time.** `ProjectConfiguration.cs:14-53`
already stores, per board, `GitHubRepoUrl`, `ClickUpBoardUrl`/`JengoWorkListId`, `LocalFolderPath`,
`PublishProjectPath`. `WorkItem.ProjectName` (:6630) is set by both monitors before
`ExecuteClaudeCodeSessionAsync` runs — so a project-context lookup keyed by `ProjectName`, injected
right there, would cover both workers and all four task types with one implementation, no
duplication.

**Prompt sizes are large and mostly type-generic, not project-specific.** `BuildTodoTaskPrompt`
≈103KB/~25.7K tokens, `BuildReviewTaskPrompt` ≈241KB/~60K tokens, `BuildWatchdogPrompt`
≈67KB/~16.8K tokens, `BuildBacklogTaskPrompt` ≈26KB/~6.5K tokens — almost entirely
byte-identical protocol/rules/knowledge-citation text repeated on every single dispatch of that
type, for every project. Only a handful of lines (task ID/URL/description) are task-specific.

**Relevant but distinct:** the general auto-memory system's `MEMORY.md` explicitly *excludes*
"code patterns, conventions, architecture, file paths, or project structure" from what gets
persisted (`memory/MEMORY.md` system instructions), because it's designed for cross-session
personal/preference memory, not for stable per-project engineering facts. That exclusion rule is
correct for its own purpose but is exactly why the facts task 788 is about (repo paths, vault
key names, board mappings) never get mechanically retained anywhere today — they're either
absent from memory by policy, or scattered across ad-hoc `jengo-knowledge-private/knowledge/*.md`
files that already happen to be filename-prefixed by project (e.g. `seo-god-*.md`,
`a client-*.md`) but require an active search to find, not an automatic injection.

## Principle

When two independently-polling dispatch loops (ClickUp vs JengoWork) both funnel into one shared
prompt-assembly method before spawning a session, a single hook in that shared method — not two
parallel hooks per worker — is the correct integration point for any cross-cutting prompt
enrichment. Check for this "fan-in" shape before assuming a feature needs implementing twice.

## Implications for Jengo

Task 788 (refined, JengoWork board 1) specifies building a mechanical/deterministic
"known project context" block from `ProjectConfiguration` + matching `knowledge/*.md` filenames,
injected once in `ExecuteClaudeCodeSessionAsync`. A future TODO-dispatch agent picking this up
should start from the file:line citations above rather than re-running Explore research to
locate the dispatch path and prompt builders.

**Connections:** [[jengo-agi-deploy-drift-gap]], [[jengowork-taskmanager-vault-key-not-clickup]]

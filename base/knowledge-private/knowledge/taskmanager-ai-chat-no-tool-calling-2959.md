---
title: TaskManager AI chat is a single-shot LLM call with zero tool-calling
source: refinement session, task 2959
type: discovery
date_integrated: 2026-09-07
tags: [taskmanager, jengowork, ai-chat, tool-calling, refinement, github-integration]
relevance_to_jengo: TaskManager is Jengo's own dogfooded task tool; any future "make the chat
  smarter" request starts from this exact gap map, and the sibling-task-reuse pattern below is
  itself reusable for any refinement session.
---

# TaskManager AI chat gap map (as of 2026-09-07)

## Core Claims
1. The AI chat lives entirely on `origin/develop` (shipped in commit `30a8158`, "AI chat panel
   + Start Jengo now dispatch in task detail [476] (#58)") - the ambient `main` checkout is
   31 commits stale and predates it, so a naive grep against the local checkout finds nothing.
2. Backend: `TaskAiChatService.GetReplyAsync` (`TaskManager.Api/Services/TaskAiChatService.cs:40-84`)
   sends a plain OpenAI-compatible `{model, messages}` body - no `tools`/`functions` field
   anywhere, no tool-dispatch loop, no tool registry. It is a genuine single-shot call.
3. The system prompt (`TaskAiChatService.cs:49-53`) injects only the task's title, board name,
   lane name, priority, and description - no comments, no PR/repo data, no other tasks. This is
   why a question like "is the pull request merged" produces a generic "I don't have access to
   that" answer: the model has neither the data nor a way to go get it.
4. No GitHub API integration exists anywhere in the codebase (confirmed independently in this
   session and in the sibling investigation for task 1732 the same day) - `GitChurnService.cs`/
   `RepoWatchService.cs` only shell out to the local `git` binary for commit-churn stats, never
   a remote/API call, and there is no PAT/credential configured.
5. The chat is strictly per-task (`TaskChatPanel.tsx:13` takes `itemId` as a prop, calls
   `/api/tasks/{itemId}/chat`), but there is no field anywhere linking a task to a specific git
   branch or PR - so even a "check my PR" tool has nothing to look up yet.

## Connections to Existing Knowledge
[[taskmanager-git-branch-pr-status-no-existing-plumbing-1732]] - same underlying gap (no
GitHub API integration, no task-to-branch/PR link), discovered independently the same day for
a different feature (a dedicated branch/PR status panel, task 1732, currently `needs input`
pending a scope decision). Any tool/feature on TaskManager that needs real PR data should
reuse whichever task-to-PR linkage 1732 lands on, not invent a second one - task 2959 was
refined with 1732 named as a HARD PREDECESSOR for exactly this reason, while still being
buildable and moved to `refined` (see the "read-only tools now, decide on write/action tools
later" scoping in 2959's Decision proposal comment).

## Actionable Takeaways
- Before drafting a spec for any TaskManager AI-chat capability, read this doc first - the
  gaps (no tools field, no GitHub API, no task-to-PR link) haven't changed unless a PR since
  added them.
- When a ticket asks for something vague and huge ("same capabilities as Jengo AGI"), scope
  the refined ticket to the concrete symptom actually reported (here: answering real questions
  about the task, not literal parity with Jengo AGI's full action-taking surface) and push the
  broader ambiguity into a Decision proposal comment rather than blocking on it - "read-only
  now, write/action capability as a separate follow-up" is a safe, buildable default split for
  this class of AI-agent-capability request, since read access never risks corrupting task
  state and write/action access always deserves its own confirmation/safety design.
- Worth checking for ANY refinement session, not just this one: grep sibling tasks on the same
  board refined the same day before writing Technical notes from scratch - a same-day sibling
  investigation can hand you the exact gap map (file:line citations included) for free, as it
  did here via 1732's knowledge doc.

---
title: Task 4870 (inject the AI Context Registry bootstrap into AGI prompts) - premise was false: AGI dispatch has no user, the owner rejected it; decision proposal + needs input instead of re-refining
source: JengoWork task 4870 (backlog re-refinement after a human pushback comment), jengo-agi Services/AgentCoordinator.cs BuildDispatchPrompt, task 4866 split note
type: pattern
date_integrated: 2026-10-04
tags: [jengoknowledge, context-registry, jengo-agi, refinement, premise-audit, scope-split, needs-input]
relevance_to_jengo: any "wire feature X into Jengo AGI prompts" ticket, and any split-off follow-up ticket that inherits its parent's premise
---

# Core Claims

Task 4870 was the AGI-wiring slice split out of the AI Context Registry epic (4866): "every dispatched
agent prompt starts with the connected user's registry bootstrap". It was refined the same day to
`refined` (value 13 / effort 8 / intent_confidence 50) and ~40 minutes later the owner commented: "jengo
agi has nothing to do with the user's context when it's running the jengowork worker or the other
agents. we dont need to include any user context there." The task came back in `backlog`.

The comment is correct and checkable in code. `AgentCoordinator.BuildDispatchPrompt` (the single prompt
assembly point, ~line 1303) switches on `WorkItem.Type` (ClickUpTask_TODO / REVIEW / BACKLOG /
WATCHDOG / GitHubPR / GitHubIssue) and prepends the run-correlation block and the per-PROJECT
`KnownProjectContextService.BuildContextBlock(projectConfig, work.ProjectName)`. Nothing in that path
carries a user: dispatch is keyed on a work item and a project, never on a "connected user". The
first refinement's own comment even flagged the gap ("'connected user' for unattended dispatches is
the owner of a configured key - my reading") and then specced around it instead of treating it as
the thing to verify first.

# Implications for Jengo

- **A split-off follow-up inherits its parent's premise unverified.** 4866 said "bootstrap agents";
  4870 turned that into "bootstrap Jengo AGI worker agents" without anyone asking whether a worker
  has a user. When refining an "inject X into Y" ticket, first prove Y HAS the key X is scoped by
  (here: a user). A user-scoped registry only fits a user-facing surface (an interactive assistant
  acting for a person), not a task/project worker.
- **Resting state for a human-rejected premise:** do NOT re-run refinement and do NOT PUT a new
  description over the old one (a fresh spec would be manufactured scope). One comment with the
  decision proposal (A close / B re-point at the user-facing surface / C project facts only, with a
  recommendation and a one-letter ask), lower `intent_confidence` honestly (50 -> 10) and `value`
  (13 -> 1), status `needs input`. Agents cannot set done/closed/obsolete, so "close it" is itself a
  human ask and must be said out loud in the comment. Same family as the SIXTH-branch live-status
  guard (collapsed-to-backlog mid human decision), differing only in that the human answered with a
  rejection rather than a question.
- 4866-4869 are unaffected: 4867 reads AGI's project map INTO the registry (opposite direction).
  The registry's real consumers are user-facing assistants; the Assistant Gateway half has no repo
  or doc on this host (grep of knowledge-private and jengo-agi: zero hits), so it cannot be specced
  until the owner says where it lives.
- Shell trap hit twice this session: the Jengo AGI URL slug is NOT the task id; the
  v2 API takes the numeric id (`/api/v2/task/4870`) and answers the slug with the SPA's index.html
  (HTTP 200, `<!doctype html>`), which `json.load` reports as "Expecting value: line 1 column 1".

# Connections to Existing Knowledge

- [[jengoknowledge-context-registry-4866-refined-phase1-mcp-bridge-forces-project-slug]] - the parent
  split; its fact 3 (a user-keyed feature must return `no_user_context` for unowned keys) is exactly
  why a keyless worker can never be a registry consumer.
- [[jengo-components-extraction-whatsapp-premise-wrong-721]] and
  [[jengo-components-extraction-verified-premise-false-preserve-what-exists-698]] - same class: a
  ticket premise contradicted by the code, caught by reading the real call path.
- [[advisory-task-must-verify-premise-against-git-not-clickup-status-869etvab8]] - verify premises
  against the source of truth, not against another ticket's wording.

# Correction 2026-10-08 (task 5122)

The claim above that the Assistant Gateway "has no repo or doc" is superseded: it is <github-org>/jengo-assistant-gateway (private, develop, skeleton created 2026-09-29), found by listing the GitHub side instead of searching the local disk. See [[jengo-assistant-gateway-5122-repo-exists-skeleton-agi-link-cannot-work]]. Task 4870 itself is now obsolete.

# Task 5555 - wire Jengo's pause flow to record blocked_url: refined, conf 70, effort 13

Date: 2026-10-14. Project: TaskManager (JengoWork board 3). BACKLOG dispatch, status refined.
Follow-up of 5535 (see [[taskmanager-5535-fabricated-pipeline-trail-task-in-acceptance-agents-cannot-move-back-built-from-scratch]]).

## What the refinement found (all checked against origin/develop and the PR branch)
- **"TaskManager now stores blocked_url" is only true on an open PR.** PR <github-org>/taskmanager#355
  (branch feature/5535-intervene-blocked-page) is not merged; `git grep blocked_url origin/develop`
  is empty and docs/in-context-intervention.md only exists on the branch. Treated as a HARD
  PREDECESSOR (first Done-when box), not as `needs input`: it is sequencing, not a the owner call.
- **jengo-agi has no code-level "browser step".** Agent sessions are Claude CLI runs that PUT the
  status themselves with curl/MCP; the page they were on exists only inside the agent's own
  Playwright script. So the "pause path" is the shared `ClickUpHumanStyle` const in
  Services/AgentCoordinator.cs (it already carries the task 5426 needs-input rule and is injected
  into all four prompt builders). The only programmatic parks in C# (TaskScoreGate.cs ->
  `needs input`) have no page, so they send no blocked_* fields.
- **A bad blocked_url fails the park itself.** `BlockedContext.Apply` runs before the status
  block in `ClickUpV2Controller.UpdateTask` and returns HTTP 400, nothing saved: one URL with
  `user:pass@` or a non-http scheme (about:blank, file:) means the task is NOT moved. Client-side
  sanitising is a correctness need, not just hygiene. A selector without a URL is also a 400.
- **MCP:** `update_task` uses `PUT /api/v2/task/{id}` and can carry the fields together with
  `status`; `update_task_status(status_id)` goes through native `POST /api/items/{id}/move`,
  which cannot. Say so in its description.

## Spec decisions (open, not blocking)
- Sanitising beyond the task text (drop #fragment and token/code/key/password/session query
  values) is my addition - unconfirmed, hence intent_confidence 70.
- A wrapper that records the last failed page automatically (instead of trusting the agent to
  read page.url) would be sturdier but is a bigger design; left out of scope.

## Reuse
- Before taking "X now stores/supports Y" in a follow-up task at face value: `git grep` the field
  on origin/develop and read the PR state. On this host `gh pr view` on <github-org> repos can fail
  with "Could not resolve to a Repository" under the ambient token; use
  `GH_TOKEN=$(git credential fill ... username=<ci-account>) gh api repos/<o>/<r>/pulls/<n>`.
- JengoWork description cap is 2485 chars: the first two drafts were 2757 and 2653; budget the
  Technical notes to 4 bullets from the start.

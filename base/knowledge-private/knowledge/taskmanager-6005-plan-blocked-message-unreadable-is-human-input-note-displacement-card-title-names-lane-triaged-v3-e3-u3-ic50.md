# TaskManager 6005: "plan-blocked lane blocker message is unreadable" is mostly the 5999 system-note displacement (triaged V3/E3/U3/IC50, prioritize input)

Date: 2026-10-20. Board 3 (Jengo Work), meeting-sourced from A8NAKO. Dispatched under the TODO template while the live status was `prioritize backlog`, so it was handled as a score-first triage (no worktree, no PR, no code).

## What happened

- The ticket (written by the meeting connector) says the message in the "plan blocked" lane is unreadable on the Needs Human Attention (NHA) screen and asks for a CTA (Mark resolved / Remove blocker).
- Transcript A8NAKO 07:59:56-08:00:11 UTC: the owner reads a card title, "add and remove task blockers, so the plan block lane ...", and says "it should have a message here that is clear ... it isn't clear now." He names no lane. The card was task 5621 ("Let people and agents add and remove task blockers, so the plan blocked lane shows them"), which sat in an execute lane, not in plan blocked. The connector took the lane name from the CARD TITLE.
- The card callout is the task's newest comment (`HumanViewController.BuildAsync`, then `HumanViewText.Callout`, 280 chars). 5621's newest comment at 07:59 UTC was the server note `[HUMAN-INPUT] The agent was unassigned: this task is waiting on a person, not on an agent.` (comment 30101, 07:21:51 UTC). The next comment on 5621 came at 08:09 UTC. So the unclear message was the system note replacing the agent's question: the same cause as task 5999.
- Real plan-blocked cards (kind `blocked`) use the same callout; those WITH open blocker edges leave the columns for the collapsed "Waiting on other tasks" list (blocker titles and lanes, no reason). The 5621 "Blocked by" panel section already shipped (PR #485); auto-return is 5954 (plan backlog).

## Decision

Scores V3/E3/U3/IC50 stored as sent (all on the 1,2,3,5,8,13 scale). Moved to `prioritize input` with a one-line ask: A = fold into 5999 (recommended; about E2), B = keep a separate slice (plan-blocked card shows PlanBlock reason + blockers, plus a move-back button). the owner assigned (the server posts a `[HUMAN-INPUT]` notice 2 comments later; it sits over the ask, the very bug in question).

## Reusable lessons

- Before trusting a meeting-sourced ticket's lane/screen name, compare the transcript timestamp with the comment timeline of the card he was reading (`GET /api/v2/task/{id}/comment`, ms epoch to UTC). The newest comment at that second is the callout he saw. Transcript times are UTC.
- A ticket title containing a lane name may have copied it from a card TITLE. Check the live lane of the named card.
- Agents cannot mark obsolete, so a duplicate/fold-in question goes to a human in `prioritize input`.

Related: 5999 (callout should take the newest NON-system comment), 6025 (needs-input banner shows a reply box, not the question), 5554 (blocked reason in the task panel), 5438 (plan blocked lane), 5621, 5954.

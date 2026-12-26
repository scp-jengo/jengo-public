---
title: TaskManager Worklog four-eyes (task 4687) - refined after the owner's decision; facts any approval/separation-of-duties rule inherits
source: JengoWork task 4687 (board 3, TaskManager), refinement session 2026-10-04
type: discovery
date_integrated: 2026-10-04
tags: [taskmanager, worklog, four-eyes, separation-of-duties, refinement, rescope]
relevance_to_jengo: any future task that adds a rule on who may confirm/approve worklog time (or billing) hits the same four code facts below; the refinement pattern (backlog after a human decision, old scope already shipped) recurs
---

# Worklog four-eyes (4687): what the refinement found

## Core Claims
1. The ticket came back to `backlog` after a human decision comment (it had been `needs input`). Items 2-5 were already merged (PR #265, #260). The right move was the "intentional re-scope" branch (see `clickup-intentional-rescope-via-comment-vs-accidental-requeue-869ekj972.md`): verify the delivered items, rewrite title+description around only the remaining item, close out the old scope in one comment, move to `refined`. Not `testing`, because the remaining item (four-eyes) was still unbuilt.
2. the owner's decision (2026-10-04, in Dutch) delegated the exact rule ("do your recommended solution") and then fixed three constraints: switchable per board, visible per task even when the board switch is off, enforced when on. Delegation means no `needs input`: choose the rule, state it in the spec, list the readings in the confidence comment.
3. Rule chosen: the approver must differ from whoever *prepared* the time - the person who entered it or owns it; for agent/system time, the person who confirmed it. No admin override.

## Code facts a four-eyes (or any approval) rule inherits - verified on develop
- `WorklogController.Transition` is the only code that sets `ApprovalState = approved` (grep `ApprovalState =` across `TaskManager.Api`). The MCP confirm/transition tools call the same endpoint, so one server-side check covers REST and MCP.
- Who confirmed/approved is NOT on `TimeEntry`; it exists only as `TimeEntryAuditLogs` rows (`Action=transition`, `ActorUserId`). `GET /api/worklog/invoice-ready` already derives `ApprovedBy*` from the last approve row - the existing precedent for deriving it.
- Split copies `ApprovalState` onto the two parts without writing a transition row for them, so a confirmer derived from the audit log is lost on a split confirmed entry. Merge sets `CreatedByUserId` to the merging user and the state to the least-advanced source. Any rule keyed on creator/confirmer must carry them through both.
- `MaySee` limits non-admins to entries they own or created (list AND transition). So only admins can approve other people's time; with a single human admin, that admin's own time cannot be approved while four-eyes is on. Worth stating in the spec because it is a surprising consequence of an otherwise simple rule.
- Precedents to copy: per-board admin-only gate = `PUT /api/boards/{id}/deploy-verification` guarded by `IamAuthorization.MayOverrideDataGates` (admin and not an agent), column added with `TryExec("ALTER TABLE Boards ADD COLUMN ...")` in `Program.cs` (no EF migration - the schema is self-healed); self-approval refusal = `WorkflowApprovalsController`.

## Process lessons
- `gh auth token -u <ci-account>` printed a 7-character invalid token on this host (HTTP 401) and the default token is <ambient-account>, so `gh pr view` could not see <github-org>/taskmanager. A token-free merge check worked: `git fetch origin` then `git log origin/develop --oneline | grep -E '#265|#260'` (the squash/merge commit subjects carry the PR number; the merge commit hashes were `f860e48` and `7be1637`).
- A design-heavy spec translated to English overflowed the 2485-char cap (first draft 3216 after CRLF inflation) and took four trim passes. Next time: draft to about 2200 from the start and put the rule's rationale and the open readings in the confidence comment, not the description.

## Cross-connections
- `clickup-intentional-rescope-via-comment-vs-accidental-requeue-869ekj972.md` (the re-scope branch this followed)
- `taskmanager-worklog-evidence-connectors-4824-refined-no-dedupe-key-no-consent-gate-meet-attendance-names-only.md` (same Worklog domain, same refinement style)
- `jengowork-task-put-description-utf8-mojibake-task397.md` (why the description and comment were kept ASCII)
